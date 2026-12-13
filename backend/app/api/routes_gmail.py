"""Gmail fetch endpoints.

    GET /api/v1/gmail/unread          unread → MailIntakeAgent → NormalizedEmail
    GET /api/v1/gmail/unread/triage   ... → TriageAgent → classification

No Action / Deadline / Priority agents.
"""

from __future__ import annotations

import base64
import binascii
import hmac
import json
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Depends, Header, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.agents.action_agent import ActionAgent
from app.agents.amar_orchestrator import AMAROrchestrator
from app.agents.deadline_agent import DeadlineAgent
from app.agents.intake_agent import MailIntakeAgent
from app.agents.priority_agent import PriorityAgent
from app.agents.triage_agent import TriageAgent
from app.api.deps import (
    get_action_agent,
    get_amar_orchestrator,
    get_db,
    get_deadline_agent,
    get_gmail_service,
    get_gmail_sync_service,
    get_intake_agent,
    get_persistence_service,
    get_priority_agent,
    get_settings,
    get_triage_agent,
)
from app.core.config import Settings
from app.core.logging_setup import secure_logger
from app.db.base import utcnow
from app.services.persistence_service import PersistenceService
from app.services.action_pipeline import fetch_unread_actions
from app.services.amar_pipeline import process_unread
from app.services.deadline_pipeline import fetch_unread_deadlines
from app.services.gmail_pipeline import fetch_unread_normalized
from app.services.gmail_service import GmailService
from app.services.gmail_sync_service import (
    GmailSyncService,
    find_user_pks_for_email,
    sync_connected_user,
)
from app.services.priority_pipeline import fetch_unread_priorities
from app.services.triage_pipeline import fetch_unread_triaged

logger = secure_logger("agent_amar.gmail_routes")

router = APIRouter(prefix="/api/v1/gmail", tags=["gmail"])


class PubSubMessage(BaseModel):
    model_config = ConfigDict(extra="allow")
    data: str
    messageId: str | None = None
    publishTime: str | None = None


class PubSubPushEnvelope(BaseModel):
    model_config = ConfigDict(extra="allow")
    message: PubSubMessage
    subscription: str | None = None


@router.get("/unread")
def get_unread(
    max_results: int = Query(default=10, ge=1, le=100),
    gmail: GmailService = Depends(get_gmail_service),
    intake: MailIntakeAgent = Depends(get_intake_agent),
) -> dict:
    """Fetch unread Gmail messages and normalize each one."""
    return fetch_unread_normalized(gmail, intake, max_results=max_results)


@router.get("/unread/triage")
def get_unread_triage(
    max_results: int = Query(default=10, ge=1, le=100),
    gmail: GmailService = Depends(get_gmail_service),
    intake: MailIntakeAgent = Depends(get_intake_agent),
    triage: TriageAgent = Depends(get_triage_agent),
) -> dict:
    """Fetch unread messages, normalize, then classify each with the Triage Agent."""
    return fetch_unread_triaged(gmail, intake, triage, max_results=max_results)


@router.get("/unread/actions")
def get_unread_actions(
    max_results: int = Query(default=10, ge=1, le=100),
    gmail: GmailService = Depends(get_gmail_service),
    intake: MailIntakeAgent = Depends(get_intake_agent),
    triage: TriageAgent = Depends(get_triage_agent),
    action: ActionAgent = Depends(get_action_agent),
) -> dict:
    """Fetch unread messages → normalize → classify → detect required actions."""
    return fetch_unread_actions(gmail, intake, triage, action, max_results=max_results)


@router.get("/unread/deadlines")
def get_unread_deadlines(
    max_results: int = Query(default=10, ge=1, le=100),
    gmail: GmailService = Depends(get_gmail_service),
    intake: MailIntakeAgent = Depends(get_intake_agent),
    triage: TriageAgent = Depends(get_triage_agent),
    action: ActionAgent = Depends(get_action_agent),
    deadline: DeadlineAgent = Depends(get_deadline_agent),
) -> dict:
    """Fetch unread messages → normalize → classify → actions → extract deadlines."""
    return fetch_unread_deadlines(
        gmail, intake, triage, action, deadline, max_results=max_results
    )


@router.get("/unread/priorities")
def get_unread_priorities(
    max_results: int = Query(default=10, ge=1, le=100),
    gmail: GmailService = Depends(get_gmail_service),
    intake: MailIntakeAgent = Depends(get_intake_agent),
    triage: TriageAgent = Depends(get_triage_agent),
    action: ActionAgent = Depends(get_action_agent),
    deadline: DeadlineAgent = Depends(get_deadline_agent),
    priority: PriorityAgent = Depends(get_priority_agent),
) -> dict:
    """Full pipeline: normalize → classify → actions → deadlines → priority score."""
    return fetch_unread_priorities(
        gmail, intake, triage, action, deadline, priority, max_results=max_results
    )


@router.get("/unread/process")
def get_unread_process(
    max_results: int = Query(default=10, ge=1, le=100),
    persist: bool = Query(default=True, description="persist Final Decisions to the DB"),
    gmail: GmailService = Depends(get_gmail_service),
    intake: MailIntakeAgent = Depends(get_intake_agent),
    orchestrator: AMAROrchestrator = Depends(get_amar_orchestrator),
    persistence: PersistenceService = Depends(get_persistence_service),
) -> dict:
    """Full pipeline per unread email → Final Decision Object, persisted to SQLite.

    Idempotent: calling this repeatedly updates the same email rows (and appends
    a ProcessingRun) — it never duplicates emails, actions or deadlines.
    """
    return process_unread(
        gmail, intake, orchestrator,
        max_results=max_results,
        persistence=persistence if persist else None,
    )


@router.post("/sync")
def gmail_incremental_sync(
    gmail: GmailService = Depends(get_gmail_service),
    intake: MailIntakeAgent = Depends(get_intake_agent),
    orchestrator: AMAROrchestrator = Depends(get_amar_orchestrator),
    persistence: PersistenceService = Depends(get_persistence_service),
    sync: GmailSyncService = Depends(get_gmail_sync_service),
) -> dict:
    """Incremental Gmail sync (Phase 12).

    First call after connecting only records the monitoring baseline (current
    mailbox ``historyId``) and processes nothing. Later calls use the Gmail
    History API to process **only newly added messages** since the last
    successful sync. Idempotent — safe to call repeatedly / alongside the
    background scheduler (a concurrent run returns ``status: skipped_locked``).
    """
    return sync.sync_new_messages(
        gmail, intake=intake, orchestrator=orchestrator, persistence=persistence
    )


@router.get("/sync/status")
def gmail_sync_status(
    sync: GmailSyncService = Depends(get_gmail_sync_service),
) -> dict:
    """Persistent Gmail monitoring baseline + progress. No Gmail call."""
    state = sync.get_state()
    if state is None:
        return {
            "monitoring": False,
            "account_email": None,
            "monitoring_started_at": None,
            "last_sync_at": None,
            "last_history_id": None,
            "watch_active": False,
            "watch_expiration": None,
        }
    exp = state.watch_expiration
    watch_active = bool(exp is not None and exp > utcnow())
    return {
        "monitoring": bool(state.last_history_id),
        "account_email": state.account_email,
        "monitoring_started_at": state.monitoring_started_at.isoformat()
        if state.monitoring_started_at else None,
        "last_sync_at": state.last_sync_at.isoformat() if state.last_sync_at else None,
        "last_history_id": state.last_history_id,
        "watch_active": watch_active,
        "watch_expiration": exp.isoformat() if exp else None,
    }


@router.post("/watch")
def gmail_register_watch(
    gmail: GmailService = Depends(get_gmail_service),
    sync: GmailSyncService = Depends(get_gmail_sync_service),
) -> dict:
    """Register or renew Gmail Pub/Sub ``users.watch`` for the current user."""
    if not sync.settings.gmail_watch_configured:
        return {
            "status": "unconfigured",
            "watch_active": False,
            "watch_expiration": None,
        }
    state = sync.ensure_watch(gmail, force=True)
    exp = state.watch_expiration if state is not None else None
    return {
        "status": "active",
        "watch_active": True,
        "watch_expiration": exp.isoformat() if exp else None,
        "last_history_id": state.last_history_id if state is not None else None,
    }


def _decode_pubsub_data(encoded: str) -> dict[str, Any]:
    raw_str = (encoded or "").strip()
    if not raw_str:
        raise HTTPException(status_code=400, detail="empty Pub/Sub message data")
    padded = raw_str + "=" * (-len(raw_str) % 4)
    try:
        # Cloud Pub/Sub sends standard base64; accept urlsafe as well.
        if "-" in padded or "_" in padded:
            decoded_bytes = base64.urlsafe_b64decode(padded.encode("ascii"))
        else:
            decoded_bytes = base64.b64decode(padded.encode("ascii"))
        payload = json.loads(decoded_bytes.decode("utf-8"))
    except (binascii.Error, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail="malformed Pub/Sub message payload") from exc
    if not isinstance(payload, dict) or not payload.get("emailAddress"):
        raise HTTPException(status_code=400, detail="Pub/Sub payload missing emailAddress")
    return payload


def _run_webhook_sync(user_pk: int, settings: Settings) -> None:
    try:
        res = sync_connected_user(user_pk, settings=settings)
        logger.info(
            "webhook sync completed: user=%s status=%s processed=%d",
            user_pk,
            res.get("status"),
            res.get("processed", 0),
        )
    except Exception:  # noqa: BLE001 — background task must never crash loop
        logger.exception("webhook sync failed for user=%s", user_pk)


@router.post("/webhook")
def gmail_pubsub_webhook(
    envelope: PubSubPushEnvelope,
    background_tasks: BackgroundTasks,
    token: str | None = Query(default=None),
    x_webhook_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    """Receive Google Cloud Pub/Sub push notifications for new Gmail mail.

    Triggered immediately whenever a message arrives in a watched mailbox.
    Decodes ``emailAddress`` + ``historyId`` and schedules an immediate
    incremental sync + full multi-agent pipeline + urgent notification pass.
    """
    expected = settings.gmail_webhook_token.strip()
    supplied = (token or x_webhook_token or "").strip()
    if not expected or not hmac.compare_digest(supplied.encode(), expected.encode()):
        raise HTTPException(status_code=403, detail="invalid webhook token")

    payload = _decode_pubsub_data(envelope.message.data)
    email_address = str(payload["emailAddress"]).strip().lower()
    history_id = str(payload["historyId"]) if payload.get("historyId") is not None else None

    user_pks = find_user_pks_for_email(db, email_address)
    for user_pk in user_pks:
        background_tasks.add_task(_run_webhook_sync, user_pk, settings)

    return {
        "status": "accepted",
        "email_matched": bool(user_pks),
        "users_triggered": len(user_pks),
        "history_id": history_id,
    }
