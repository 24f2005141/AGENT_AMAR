"""Scope stored email IDs to an account.

Revision ID: d4e5f6a7b8c9
Revises: c3b4d5e6f7a8
"""

from alembic import op
import sqlalchemy as sa

revision = "d4e5f6a7b8c9"
down_revision = "c3b4d5e6f7a8"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index("uq_emails_user_email_id", "emails", ["user_pk", "email_id"], unique=True)
    legacy_only = sa.text("user_pk IS NULL")
    op.create_index(
        "uq_emails_legacy_email_id", "emails", ["email_id"], unique=True,
        sqlite_where=legacy_only, postgresql_where=legacy_only,
    )
    op.drop_index("ix_emails_email_id", table_name="emails")
    op.create_index("ix_emails_email_id", "emails", ["email_id"])


def downgrade() -> None:
    # Create the old global uniqueness before dropping either scoped index.
    # If accounts now share an ID, fail instead of deleting or merging mail.
    op.drop_index("ix_emails_email_id", table_name="emails")
    op.create_index("ix_emails_email_id", "emails", ["email_id"], unique=True)
    op.drop_index("uq_emails_legacy_email_id", table_name="emails")
    op.drop_index("uq_emails_user_email_id", table_name="emails")
