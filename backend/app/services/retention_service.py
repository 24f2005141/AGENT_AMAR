"""Server-side retention — keeps the backend a working window, not an archive.

See docs/LOCAL_FIRST.md. Once the device holds the corpus, the server has no
reason to keep every email it has ever classified. This sweep deletes rows past
a configurable age so the database stays small and a breach exposes a recent
window rather than a user's entire mail history.

Why age and not acknowledgement
-------------------------------
The delivery outbox deliberately stores no per-device cursor (that is what
keeps multi-device correct for free), so the server cannot know that every
device has pulled a given email. Age is the bound that always holds. The
safeguards that make that acceptable:

* ``RETENTION_DAYS`` defaults to **0 = disabled**. Deletion is opt-in; nobody
  gets a surprise sweep by upgrading.
* The retention window must exceed the outbox TTL, so an email can never be
  deleted while its own delivery is still queued. :func:`sweep` enforces this.
* Nothing here is the only copy. The device holds the archive, and Gmail holds
  the mail itself — a swept row is reconstructible, not lost.

Deletes cascade to actions, deadlines, processing_runs, reminders and
notifications via the ORM relationships, so this one statement is the whole
job.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import EmailRecord, PendingDelivery
from app.services.delivery_service import DEFAULT_TTL_DAYS

#: A retention window shorter than this would risk deleting an email whose
#: delivery is still sitting in the outbox.
MIN_RETENTION_DAYS = DEFAULT_TTL_DAYS + 1


class RetentionError(ValueError):
    """Configuration that would delete mail still waiting to be delivered."""


def sweep(session: Session, *, retention_days: int) -> int:
    """Delete emails older than ``retention_days``. Returns the row count.

    ``retention_days <= 0`` disables the sweep and returns 0 — the default, so
    this is inert until explicitly configured.
    """
    if retention_days <= 0:
        return 0
    if retention_days < MIN_RETENTION_DAYS:
        raise RetentionError(
            f"RETENTION_DAYS={retention_days} is shorter than the delivery "
            f"outbox TTL ({DEFAULT_TTL_DAYS}d). An email could be deleted "
            f"while its own delivery is still queued. Use "
            f"{MIN_RETENTION_DAYS} or more."
        )

    cutoff = datetime.now(timezone.utc) - timedelta(days=retention_days)

    # Age is measured on updated_at, not received_at: an old email the user
    # touched yesterday is still live state, and deleting it would make the
    # app forget a completion the user just made.
    stmt = select(EmailRecord).where(
        EmailRecord.updated_at < cutoff,
        # Belt and braces alongside MIN_RETENTION_DAYS: never delete an email
        # that still has a delivery queued, whatever the configured window.
        ~select(PendingDelivery.id)
        .where(PendingDelivery.email_id == EmailRecord.email_id)
        .exists(),
    )
    rows = list(session.execute(stmt).scalars().all())
    if not rows:
        return 0

    for row in rows:
        # ORM-level delete (not a bulk DELETE) so the configured cascades run
        # and no orphaned action/deadline/notification rows are left behind.
        session.delete(row)
    session.commit()
    return len(rows)


def stats(session: Session) -> dict[str, int]:
    """Row counts for the health endpoint — how much is actually retained."""
    return {
        "emails": session.execute(
            select(func.count()).select_from(EmailRecord)
        ).scalar_one(),
        "pending_deliveries": session.execute(
            select(func.count()).select_from(PendingDelivery)
        ).scalar_one(),
    }
