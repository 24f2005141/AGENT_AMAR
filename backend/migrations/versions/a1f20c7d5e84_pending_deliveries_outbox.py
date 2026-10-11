"""pending_deliveries outbox (Phase 20, local-first)

Adds the delivery outbox that carries a classified email to the user's devices.
See docs/LOCAL_FIRST.md.

Additive only: nothing existing is dropped here. The server keeps persisting
the full corpus for now, so this migration is safe to apply to a running
deployment and safe to reverse. The tables that this design eventually
*replaces* are dropped in a later, separate migration — deliberately not
bundled with this one, so rolling back the outbox can never destroy mail.

Revision ID: a1f20c7d5e84
Revises: 3573020f4493
Create Date: 2026-10-08

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# Custom column types used by the ORM models (EncryptedString is TEXT at the
# database level, so no special type is needed here).
import app.db.base  # noqa: F401


# revision identifiers, used by Alembic.
revision: str = "a1f20c7d5e84"
down_revision: Union[str, Sequence[str], None] = "3573020f4493"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "pending_deliveries",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_pk", sa.Integer(), nullable=False),
        sa.Column("email_id", sa.String(length=128), nullable=False),
        # EncryptedString -> TEXT; the ciphertext is opaque to SQL.
        sa.Column("payload", sa.Text(), nullable=False),
        sa.Column("created_at", app.db.base.TZDateTime(), nullable=False),
        sa.Column("updated_at", app.db.base.TZDateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_pk"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        # A reprocess replaces the queued payload instead of queueing a second,
        # stale copy of the same email.
        sa.UniqueConstraint("user_pk", "email_id", name="uq_delivery_user_email"),
        # The id is the device's cursor and must never be reused — see the
        # model. Without this, SQLite re-issues the id freed by a re-queue and
        # the replacement delivery is silently skipped.
        sqlite_autoincrement=True,
    )
    op.create_index(
        "ix_pending_deliveries_user_pk", "pending_deliveries", ["user_pk"]
    )
    op.create_index(
        "ix_pending_deliveries_email_id", "pending_deliveries", ["email_id"]
    )
    # The TTL sweep scans by age.
    op.create_index(
        "ix_pending_deliveries_created_at", "pending_deliveries", ["created_at"]
    )


def downgrade() -> None:
    op.drop_index("ix_pending_deliveries_created_at", table_name="pending_deliveries")
    op.drop_index("ix_pending_deliveries_email_id", table_name="pending_deliveries")
    op.drop_index("ix_pending_deliveries_user_pk", table_name="pending_deliveries")
    op.drop_table("pending_deliveries")
