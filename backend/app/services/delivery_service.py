"""Delivery outbox — the server→device channel for the local-first design.

See docs/LOCAL_FIRST.md. The server syncs Gmail (the only way to learn about
mail while the app is closed) and classifies it, but the result is a message in
transit rather than an archive: the device pulls it, stores it in its own
SQLite corpus, and the row is pruned.

Two properties make this cheap to run:

* **No server-side cursor.** The device sends the highest id it already holds
  and gets back what comes after. Multi-device is correct for free — two
  devices are simply two different cursors — and there is no per-device
  bookkeeping to keep consistent.
* **Bounded growth.** A device that is uninstalled never pulls again, so rows
  are swept by age rather than by acknowledgement. Delivery is best-effort and
  the corpus is reconstructible from Gmail, so a missed row is recoverable.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db.models import EmailRecord, PendingDelivery

#: How long an undelivered row survives. Long enough for a phone left in a
#: drawer over a holiday; short enough that an abandoned install cannot grow
#: the table without bound.
DEFAULT_TTL_DAYS = 30


def _detail_payload(session: Session, record: EmailRecord) -> str:
    """Serialise exactly what ``GET /emails/{id}`` returns.

    Imported lazily: the route module imports this service for the pull
    endpoint, and a module-level import here would close that cycle.
    """
    from app.api.routes_state import _email_detail

    out = _email_detail(record, session)
    return out.model_dump_json()


def enqueue(session: Session, user_pk: int | None, record: EmailRecord) -> None:
    """Queue (or re-queue) one email for the user's devices.

    Idempotent per ``(user_pk, email_id)``: a reprocess REPLACES the queued
    payload rather than appending a stale second copy. Replacing also moves the
    row to a new id, so a device that already pulled the old version sees the
    correction as a fresh delivery.

    Never raises into the caller. Enqueuing is a side effect of a pipeline pass
    that has already committed; failing to queue must not undo that work. The
    email stays in the server corpus either way, so the device recovers it on
    its next full refresh.
    """
    if user_pk is None:
        # An unowned legacy row has no device to deliver to.
        return
    try:
        exists = session.scalar(select(EmailRecord.id).where(
            EmailRecord.id == record.id, EmailRecord.user_pk == user_pk,
        ).with_for_update())
        if exists is None:
            return
        payload = _detail_payload(session, record)
        session.execute(
            delete(PendingDelivery).where(
                PendingDelivery.user_pk == user_pk,
                PendingDelivery.email_id == record.email_id,
            )
        )
        session.add(
            PendingDelivery(
                user_pk=user_pk, email_id=record.email_id, payload=payload
            )
        )
        session.commit()
    except Exception:  # pragma: no cover - defensive
        session.rollback()


def pull(
    session: Session, user_pk: int, *, after: int = 0, limit: int = 100
) -> list[PendingDelivery]:
    """Rows strictly newer than the device's cursor, oldest first.

    Ascending order matters: the device advances its cursor to the last id it
    stored, so a truncated page must leave it pointing at a contiguous prefix.
    """
    stmt = (
        select(PendingDelivery)
        .where(
            PendingDelivery.user_pk == user_pk,
            PendingDelivery.id > after,
        )
        .order_by(PendingDelivery.id.asc())
        .limit(limit)
    )
    return list(session.execute(stmt).scalars().all())


def decode(row: PendingDelivery) -> dict:
    """The stored payload as a dict, for embedding in an API response."""
    return json.loads(row.payload)


def prune(session: Session, *, ttl_days: int = DEFAULT_TTL_DAYS) -> int:
    """Delete rows older than the TTL. Returns how many went.

    Called from the worker's periodic cycle — an uninstalled device never pulls
    again, so age is the only bound that always holds.
    """
    cutoff = datetime.now(timezone.utc) - timedelta(days=ttl_days)
    result = session.execute(
        delete(PendingDelivery).where(PendingDelivery.created_at < cutoff)
    )
    session.commit()
    return result.rowcount or 0
