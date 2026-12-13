"""add watch_expiration to gmail_sync_state

Revision ID: c3b4d5e6f7a8
Revises: a1f20c7d5e84
Create Date: 2026-12-06

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

import app.db.base  # noqa: F401


revision: str = "c3b4d5e6f7a8"
down_revision: Union[str, Sequence[str], None] = "a1f20c7d5e84"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "gmail_sync_state",
        sa.Column("watch_expiration", app.db.base.TZDateTime(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("gmail_sync_state", "watch_expiration")
