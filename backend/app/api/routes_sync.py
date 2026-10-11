"""Delivery pull — the device's channel for the local-first corpus.

See docs/LOCAL_FIRST.md. The device keeps the email corpus; this endpoint hands
it whatever the server has classified since the device last looked.

The cursor lives on the DEVICE, not here: it sends the highest delivery id it
already stored and receives what follows. That keeps multiple devices correct
without the server tracking any of them.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.db.models import User
from app.services import delivery_service

router = APIRouter(prefix="/api/v1/sync", tags=["sync"])


class DeliveryOut(BaseModel):
    """One queued email, plus the cursor value the device stores with it."""

    #: Monotonic. The device records the highest value it has stored and sends
    #: it back as ``after`` next time.
    seq: int
    email_id: str
    #: The same shape as ``GET /emails/{id}`` (``EmailStateDetailOut``), so the
    #: device writes an identical local row whichever path delivered it.
    email: dict


class DeliveryPageOut(BaseModel):
    deliveries: list[DeliveryOut] = Field(default_factory=list)
    #: The cursor to send next time — the last seq in this page, or the
    #: caller's own ``after`` when the page is empty.
    cursor: int
    #: True when the page was truncated by ``limit``; pull again immediately
    #: rather than waiting for the next push.
    has_more: bool


@router.get("/deliveries", response_model=DeliveryPageOut)
def pull_deliveries(
    after: int = Query(
        default=0,
        ge=0,
        description="Highest delivery seq the device already holds. 0 = from "
        "the beginning of what the server still has queued.",
    ),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> DeliveryPageOut:
    rows = delivery_service.pull(db, user.id, after=after, limit=limit)
    deliveries = [
        DeliveryOut(
            seq=row.id,
            email_id=row.email_id,
            email=delivery_service.decode(row),
        )
        for row in rows
    ]
    return DeliveryPageOut(
        deliveries=deliveries,
        cursor=deliveries[-1].seq if deliveries else after,
        has_more=len(rows) == limit,
    )
