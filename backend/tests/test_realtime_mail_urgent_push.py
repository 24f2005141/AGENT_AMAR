"""Real-time email ingestion (Gmail watch + Pub/Sub webhook) and immediate urgent push."""

from __future__ import annotations

import base64
import json
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_gmail_service, get_settings
from app.core.config import Settings
from app.db import session as db_session
from app.db.models import EmailRecord, NotificationRecord
from app.main import app
from app.repositories import NotificationRepository
from app.services import gmail_sync_service as sync_mod
from app.services import push_service as push_mod
from app.services.fcm_client import FcmClient, FcmResult
from app.services.gmail_service import GmailService
from app.services.gmail_sync_service import GmailSyncService
from app.services.persistence_service import PersistenceService
from app.services.push_service import PushNotificationService, render_copy
from tests.auth_helpers import seed_user
from tests.fakes import FakeGmailResource, minimal_raw_message
from tests.persistence_helpers import decision_for, default_user_pk, internship_email
from tests.triage_helpers import make_email


class _RecordingFcm(FcmClient):
    def __init__(self) -> None:
        self.sent: list[dict] = []

    @property
    def enabled(self) -> bool:
        return True

    def send(self, token: str, *, title: str, body: str, data: dict[str, str]) -> FcmResult:
        self.sent.append({"token": token, "title": title, "body": body, "data": data})
        return FcmResult(ok=True)


def _pubsub_envelope(email_address: str, history_id: str | int = "200") -> dict:
    raw = json.dumps({"emailAddress": email_address, "historyId": history_id}).encode("utf-8")
    return {
        "message": {
            "data": base64.b64encode(raw).decode("ascii"),
            "messageId": "msg-pubsub-1",
        },
        "subscription": "projects/demo/subscriptions/gmail-push",
    }


def test_urgent_email_creates_urgent_notification_and_pushes_immediately(db, monkeypatch):
    uid = default_user_pk(db)
    fake_fcm = _RecordingFcm()
    monkeypatch.setattr(push_mod, "build_fcm_client", lambda *a, **k: fake_fcm)
    PushNotificationService(db).register_device(uid, fcm_token="urgent-phone-1")
    db.commit()

    email = internship_email("gmail_urgent_arrival")
    rec = PersistenceService(db, user_pk=uid).persist_decision(email, decision_for(email))

    notes = NotificationRepository(db).list_by_email(rec.id)
    assert len(notes) == 1
    assert notes[0].severity == "URGENT"
    assert notes[0].reminder_level == "URGENT"
    assert len(fake_fcm.sent) == 1
    assert fake_fcm.sent[0]["title"] == "Urgent email"
    assert fake_fcm.sent[0]["data"]["severity"] == "URGENT"
    assert fake_fcm.sent[0]["data"]["email_id"] == "gmail_urgent_arrival"


def test_critical_imminent_email_pushes_an_urgent_alert_on_arrival(db, monkeypatch):
    uid = default_user_pk(db)
    fake_fcm = _RecordingFcm()
    monkeypatch.setattr(push_mod, "build_fcm_client", lambda *a, **k: fake_fcm)
    PushNotificationService(db).register_device(uid, fcm_token="alarm-phone-1")
    db.commit()

    now = datetime(2026, 9, 5, 17, 30, tzinfo=timezone.utc)
    email = internship_email("gmail_crit_imminent").model_copy(
        update={
            "subject": "URGENT FINAL CALL: Exam & Placement Form due in 30 mins",
            "body": (
                "URGENT! Act now: submit form https://forms.gle/x and upload resume "
                "by 5 September 2026, 6:00 PM UTC."
            ),
            "received_at": now,
        }
    )
    rec = PersistenceService(db, user_pk=uid).persist_decision(
        email, decision_for(email, now=now)
    )
    notes = NotificationRepository(db).list_by_email(rec.id)
    assert rec.priority_level == "CRITICAL"
    assert notes[0].severity == "URGENT"
    assert notes[0].requires_alarm is False
    assert fake_fcm.sent[0]["data"]["requires_alarm"] == "false"


def test_render_copy_distinguishes_normal_urgent_and_alarm():
    assert render_copy("new_priority_email")[0] == "Important email"
    assert render_copy("new_priority_email", severity="URGENT")[0] == "Urgent email"
    assert render_copy("new_priority_email", requires_alarm=True)[0].startswith("Urgent")


def test_high_non_urgent_email_keeps_normal_initial_severity(db):
    uid = default_user_pk(db)
    email = make_email(
        sender="prof@college.edu",
        subject="Course syllabus reference notes",
        body="Please review the attached notes before next month.",
    ).model_copy(update={"email_id": "gmail_high_only", "thread_id": "t_high"})
    dec = decision_for(email)
    # Force HIGH priority without URGENT/CRITICAL or WITHIN_1H
    dec.data["priority_level"] = "HIGH"
    dec.data["proximity_bucket"] = "LATER"
    dec.data["routing"]["notify"] = True
    rec = PersistenceService(db, user_pk=uid).persist_decision(email, dec)
    notes = NotificationRepository(db).list_by_email(rec.id)
    assert len(notes) == 1
    assert notes[0].severity == "NORMAL"


def test_sync_immediately_runs_deadline_check_for_new_mail(db, monkeypatch):
    uid = default_user_pk(db)
    fake_fcm = _RecordingFcm()
    monkeypatch.setattr(push_mod, "build_fcm_client", lambda *a, **k: fake_fcm)
    PushNotificationService(db).register_device(uid, fcm_token="sync-phone-1")
    db.commit()

    # Fixed midday UTC (17:30 IST — outside quiet hours)
    now = datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    fake = FakeGmailResource(history_id="100", email="me@gmail.com")
    svc = GmailSyncService(db, user_pk=uid)
    svc.ensure_baseline(GmailService(service=fake), now=now)

    # New email arrives with a deadline 40 minutes away -> REMINDER/URGENT/ALARM on arrival
    raw = minimal_raw_message(
        "m_due_soon",
        subject="Summer Internship 2026 - urgent form closes today",
        body=(
            "Urgent! Apply via https://forms.gle/x today before "
            "1 June 2026, 12:10 PM UTC."
        ),
    )
    raw["payload"]["headers"][0]["value"] = "Placement <placement@college.edu>"
    fake.history_id = "120"
    fake.history = [{"id": 110, "added_message_ids": ["m_due_soon"]}]
    fake.messages = {"m_due_soon": raw}

    res = svc.sync_new_messages(GmailService(service=fake), now=now)
    assert res["processed"] == 1
    assert len(fake_fcm.sent) >= 1
    assert any(s["data"]["severity"] in ("URGENT", "ALARM") for s in fake_fcm.sent)


def test_ensure_watch_registers_and_skips_when_fresh(db):
    uid = default_user_pk(db)
    cfg = Settings(
        gmail_pubsub_topic="projects/test-proj/topics/gmail-events",
        gmail_watch_label_ids="INBOX",
        gmail_watch_renew_hours=24,
    )
    now = datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    future_ms = int((now + timedelta(days=6)).timestamp() * 1000)
    fake = FakeGmailResource(history_id="300", email="watch@gmail.com", watch_expiration_ms=future_ms)
    svc = GmailSyncService(db, user_pk=uid, settings=cfg)

    state = svc.ensure_baseline(GmailService(service=fake), now=now)
    assert state.watch_expiration is not None
    watch_calls = [c for c in fake.calls if c[0] == "users.watch"]
    assert len(watch_calls) == 1
    assert watch_calls[0][1]["body"]["topicName"] == "projects/test-proj/topics/gmail-events"

    # Second call while watch is still valid > 24h away does not re-call API
    svc.ensure_watch(GmailService(service=fake), now=now)
    assert len([c for c in fake.calls if c[0] == "users.watch"]) == 1

    # Forced renewal or near-expiration re-registers
    svc.ensure_watch(GmailService(service=fake), now=now + timedelta(days=5, hours=12))
    assert len([c for c in fake.calls if c[0] == "users.watch"]) == 2


def test_watch_and_status_endpoints(db):
    cfg = Settings(
        gmail_pubsub_topic="projects/test-proj/topics/gmail-events",
        gmail_watch_label_ids="INBOX",
    )
    fake = FakeGmailResource(history_id="500", email="me@gmail.com")
    app.dependency_overrides[get_gmail_service] = lambda: GmailService(service=fake)
    app.dependency_overrides[get_settings] = lambda: cfg
    try:
        client = TestClient(app)
        r = client.post("/api/v1/gmail/watch")
        assert r.status_code == 200
        assert r.json()["status"] == "active"
        assert r.json()["watch_active"] is True

        status = client.get("/api/v1/gmail/sync/status").json()
        assert status["watch_active"] is True
        assert status["watch_expiration"] is not None
    finally:
        app.dependency_overrides.pop(get_gmail_service, None)
        app.dependency_overrides.pop(get_settings, None)


def test_webhook_triggers_pipeline_and_sends_urgent_notification(db, monkeypatch):
    uid = seed_user(sub="webhook-user-1", email="alertuser@gmail.com")
    fake_fcm = _RecordingFcm()
    monkeypatch.setattr(push_mod, "build_fcm_client", lambda *a, **k: fake_fcm)
    PushNotificationService(db).register_device(uid, fcm_token="webhook-device-1")
    db.commit()

    fake = FakeGmailResource(history_id="100", email="alertuser@gmail.com")
    GmailSyncService(db, user_pk=uid).ensure_baseline(
        GmailService(service=fake), account_email="alertuser@gmail.com"
    )

    # Simulate a newly received urgent email in Gmail
    raw = minimal_raw_message(
        "m_pubsub_urgent",
        subject="Urgent Placement Registration Closing Soon",
        body="Urgent! Apply via https://forms.gle/x immediately for Summer Internship 2026.",
    )
    raw["payload"]["headers"][0]["value"] = "Placement <placement@college.edu>"
    fake.history_id = "150"
    fake.history = [{"id": 120, "added_message_ids": ["m_pubsub_urgent"]}]
    fake.messages = {"m_pubsub_urgent": raw}

    def _fake_sync_connected_user(target_uid: int, *, settings=None, gmail=None):
        with db_session.db_session() as s:
            return GmailSyncService(s, user_pk=target_uid, settings=settings).sync_new_messages(
                GmailService(service=fake)
            )

    monkeypatch.setattr("app.api.routes_gmail.sync_connected_user", _fake_sync_connected_user)
    cfg = Settings(gmail_webhook_token="secret-hook-123")
    app.dependency_overrides[get_settings] = lambda: cfg
    try:
        client = TestClient(app)

        # Wrong token -> 403
        bad = client.post(
            "/api/v1/gmail/webhook?token=wrong",
            json=_pubsub_envelope("alertuser@gmail.com", "150"),
        )
        assert bad.status_code == 403

        app.dependency_overrides[get_settings] = lambda: Settings(gmail_webhook_token="")
        unconfigured = client.post(
            "/api/v1/gmail/webhook",
            json=_pubsub_envelope("alertuser@gmail.com", "150"),
        )
        assert unconfigured.status_code == 403
        app.dependency_overrides[get_settings] = lambda: cfg

        # Malformed payload -> 400
        malformed = client.post(
            "/api/v1/gmail/webhook?token=secret-hook-123",
            json={"message": {"data": "not-valid-base64!!!"}},
        )
        assert malformed.status_code == 400

        # Valid Pub/Sub notification -> immediately runs pipeline & sends urgent push
        ok = client.post(
            "/api/v1/gmail/webhook?token=secret-hook-123",
            json=_pubsub_envelope("AlertUser@gmail.com", "150"),
        )
        assert ok.status_code == 200
        body = ok.json()
        assert body["status"] == "accepted"
        assert body["email_matched"] is True
        assert body["users_triggered"] == 1
    finally:
        app.dependency_overrides.pop(get_settings, None)

    db.expire_all()
    rec = db.query(EmailRecord).filter_by(email_id="gmail_m_pubsub_urgent", user_pk=uid).one()
    assert rec.priority_level in ("URGENT", "CRITICAL")
    notes = db.query(NotificationRecord).filter_by(email_pk=rec.id).all()
    assert notes and notes[0].severity in ("URGENT", "ALARM")
    assert len(fake_fcm.sent) >= 1
    assert fake_fcm.sent[0]["token"] == "webhook-device-1"
    assert fake_fcm.sent[0]["data"]["severity"] in ("URGENT", "ALARM")
    assert fake_fcm.sent[0]["title"] == "Urgent email"
