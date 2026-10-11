"""Phase 20 — delivery outbox + server retention (local-first).

What matters here is not that rows appear, but that the device can never be
made to skip an email and that retention cannot delete mail still in flight.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app.db.models import EmailRecord, PendingDelivery
from app.main import app
from app.services import delivery_service, retention_service
from tests.monitor_helpers import persist_internship

client = TestClient(app)


# --- enqueue ------------------------------------------------------------

def test_persisting_an_email_queues_it_for_delivery(db):
    persist_internship(db, email_id="gmail_d1")

    rows = db.query(PendingDelivery).all()
    assert len(rows) == 1
    assert rows[0].email_id == "gmail_d1"

    # The payload is the same shape GET /emails/{id} returns, so the device
    # stores an identical row whichever path delivered it.
    payload = json.loads(rows[0].payload)
    assert payload["email_id"] == "gmail_d1"
    assert "primary_category" in payload
    assert "actions" in payload and "deadlines" in payload


def test_reprocessing_replaces_rather_than_duplicates(db):
    persist_internship(db, email_id="gmail_d1")
    first = db.query(PendingDelivery).one()

    persist_internship(db, email_id="gmail_d1")
    rows = db.query(PendingDelivery).all()

    # Exactly one row per email, and it is a NEW row — a device that already
    # pulled the old version must see the correction as a fresh delivery.
    assert len(rows) == 1
    assert rows[0].id > first.id


# --- pull ---------------------------------------------------------------

def test_pull_returns_rows_after_the_cursor_in_ascending_order(db):
    for i in range(3):
        persist_internship(db, email_id=f"gmail_p{i}")

    res = client.get("/api/v1/sync/deliveries", params={"after": 0})
    assert res.status_code == 200
    body = res.json()

    seqs = [d["seq"] for d in body["deliveries"]]
    assert len(seqs) == 3
    # Ascending is the contract that makes a mid-page crash safe: the cursor
    # always points at a contiguous prefix of what was stored.
    assert seqs == sorted(seqs)
    assert body["cursor"] == seqs[-1]
    assert body["has_more"] is False

    # A second pull from that cursor is empty — nothing is redelivered.
    again = client.get("/api/v1/sync/deliveries", params={"after": body["cursor"]})
    assert again.json()["deliveries"] == []
    assert again.json()["cursor"] == body["cursor"]


def test_pull_reports_has_more_when_truncated(db):
    for i in range(3):
        persist_internship(db, email_id=f"gmail_t{i}")

    res = client.get("/api/v1/sync/deliveries", params={"after": 0, "limit": 2})
    body = res.json()
    assert len(body["deliveries"]) == 2
    assert body["has_more"] is True


def test_pull_is_scoped_to_the_calling_user(db):
    """A second user's deliveries must never appear in this user's pull."""
    from app.api.deps import get_current_user
    from app.db.models import User

    persist_internship(db, email_id="gmail_mine")

    other = User(google_sub="other-sub", google_email="other@example.com")
    db.add(other)
    db.commit()
    db.refresh(other)
    persist_internship(db, email_id="gmail_theirs", user_pk=other.id)

    res = client.get("/api/v1/sync/deliveries", params={"after": 0})
    ids = {d["email_id"] for d in res.json()["deliveries"]}
    assert ids == {"gmail_mine"}

    prev = app.dependency_overrides.get(get_current_user)
    app.dependency_overrides[get_current_user] = lambda: other
    try:
        res2 = client.get("/api/v1/sync/deliveries", params={"after": 0})
        assert {d["email_id"] for d in res2.json()["deliveries"]} == {"gmail_theirs"}
    finally:
        app.dependency_overrides[get_current_user] = prev


# --- outbox pruning -----------------------------------------------------

def test_prune_removes_only_rows_past_the_ttl(db):
    persist_internship(db, email_id="gmail_old")
    persist_internship(db, email_id="gmail_new")

    old = db.query(PendingDelivery).filter_by(email_id="gmail_old").one()
    old.created_at = datetime.now(timezone.utc) - timedelta(days=45)
    db.commit()

    assert delivery_service.prune(db, ttl_days=30) == 1
    assert {r.email_id for r in db.query(PendingDelivery).all()} == {"gmail_new"}


# --- retention ----------------------------------------------------------

def test_retention_is_disabled_by_default(db):
    persist_internship(db, email_id="gmail_r1")
    db.query(PendingDelivery).delete()
    db.commit()
    _age(db, "gmail_r1", days=999)

    # 0 = disabled: an upgrade must never silently delete a user's mail.
    assert retention_service.sweep(db, retention_days=0) == 0
    assert db.query(EmailRecord).count() == 1


def test_retention_rejects_a_window_shorter_than_the_outbox_ttl(db):
    with pytest.raises(retention_service.RetentionError):
        retention_service.sweep(db, retention_days=retention_service.MIN_RETENTION_DAYS - 1)


def test_retention_deletes_only_old_undelivered_emails(db):
    persist_internship(db, email_id="gmail_stale")
    persist_internship(db, email_id="gmail_fresh")
    # Both have been delivered and pruned from the outbox.
    db.query(PendingDelivery).delete()
    db.commit()
    _age(db, "gmail_stale", days=200)

    swept = retention_service.sweep(db, retention_days=90)
    assert swept == 1
    assert {e.email_id for e in db.query(EmailRecord).all()} == {"gmail_fresh"}


def test_retention_never_deletes_an_email_still_queued_for_delivery(db):
    """The safety net that does not depend on the configured window."""
    persist_internship(db, email_id="gmail_inflight")
    _age(db, "gmail_inflight", days=500)

    # Its delivery is still sitting in the outbox, so it must survive even
    # though it is far past the retention window.
    assert db.query(PendingDelivery).count() == 1
    assert retention_service.sweep(db, retention_days=90) == 0
    assert db.query(EmailRecord).count() == 1


def test_retention_cascades_to_children(db):
    """A swept email must not leave orphaned actions/deadlines behind."""
    from app.db.models import ActionRecord, DeadlineRecord

    persist_internship(db, email_id="gmail_cascade")
    db.query(PendingDelivery).delete()
    db.commit()
    assert db.query(DeadlineRecord).count() > 0
    _age(db, "gmail_cascade", days=200)

    retention_service.sweep(db, retention_days=90)

    assert db.query(EmailRecord).count() == 0
    assert db.query(ActionRecord).count() == 0
    assert db.query(DeadlineRecord).count() == 0


# --- helpers ------------------------------------------------------------

def _age(db, email_id: str, *, days: int) -> None:
    """Backdate an email so the sweep sees it as old.

    Retention measures `updated_at`, not `received_at`: an old email the user
    touched yesterday is still live state.
    """
    row = db.query(EmailRecord).filter_by(email_id=email_id).one()
    row.updated_at = datetime.now(timezone.utc) - timedelta(days=days)
    db.commit()
