"""AGENT AMAR â€” SQLite to PostgreSQL Migration Script
Migrates all existing records from local agent_amar.db into the production PostgreSQL database.
Usage:
    python -m aws.migrate_sqlite_to_postgres --sqlite-path backend/agent_amar.db --postgres-url postgresql+psycopg://...
"""

import argparse
import os
import sys
from pathlib import Path
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

# Add backend directory to sys.path
_here = Path(__file__).resolve()
backend_dir = _here.parent
if backend_dir.name == "aws":
    backend_dir = backend_dir.parent
if (backend_dir / "backend").exists() and not (backend_dir / "app").exists():
    backend_dir = backend_dir / "backend"
sys.path.insert(0, str(backend_dir))

from app.db.models import (
    Base,
    User,
    AppSession,
    AuthHandoff,
    DeviceRegistration,
    OAuthCredential,
    GmailSyncState,
    EmailRecord,
    ActionRecord,
    DeadlineRecord,
    ProcessingRun,
    ClassificationFeedback,
    ReminderRecord,
    NotificationRecord,
    AuditEvent,
    PendingDelivery,
)

MODELS = [
    User,
    AppSession,
    AuthHandoff,
    DeviceRegistration,
    OAuthCredential,
    GmailSyncState,
    EmailRecord,
    ActionRecord,
    DeadlineRecord,
    ProcessingRun,
    ClassificationFeedback,
    ReminderRecord,
    NotificationRecord,
    AuditEvent,
    PendingDelivery,
]


def migrate(sqlite_path: str, postgres_url: str):
    print(f"Connecting to SQLite: {sqlite_path}")
    sqlite_engine = create_engine(f"sqlite:///{sqlite_path}")

    print(f"Connecting to PostgreSQL...")
    postgres_engine = create_engine(postgres_url)

    # Ensure tables exist in PostgreSQL
    Base.metadata.create_all(postgres_engine)

    with Session(sqlite_engine) as sqlite_session, Session(postgres_engine) as pg_session:
        for model in MODELS:
            table_name = model.__tablename__
            records = sqlite_session.execute(select(model)).scalars().all()
            print(f"Migrating table '{table_name}': {len(records)} records found...")

            count = 0
            for record in records:
                # Detach and merge/add to pg session
                sqlite_session.expunge(record)
                pg_session.merge(record)
                count += 1

            pg_session.commit()
            print(f"  -> Successfully migrated {count} records into '{table_name}'.")

    print("\nSynchronizing PostgreSQL autoincrement sequences...")
    from sqlalchemy import text
    with postgres_engine.begin() as conn:
        seq_query = text("""
            SELECT c.table_name, c.column_name, pg_get_serial_sequence('"' || c.table_name || '"', c.column_name) AS seq_name
            FROM information_schema.columns c
            WHERE c.table_schema = 'public'
              AND pg_get_serial_sequence('"' || c.table_name || '"', c.column_name) IS NOT NULL
        """)
        rows = conn.execute(seq_query).fetchall()
        for tbl, col, seq in rows:
            if seq:
                conn.execute(
                    text(f'SELECT setval(:seq, COALESCE((SELECT MAX("{col}") + 1 FROM "{tbl}"), 1), false)'),
                    {"seq": seq},
                )
                print(f"  -> Synced sequence for {tbl}.{col} -> {seq}")

    print("\nMigration completed successfully!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Migrate SQLite to PostgreSQL")
    parser.add_argument("--sqlite-path", default="backend/agent_amar.db", help="Path to SQLite db")
    parser.add_argument("--postgres-url", default=os.environ.get("DATABASE_URL"),
                        help="PostgreSQL connection string (defaults to DATABASE_URL)")
    args = parser.parse_args()

    if not args.postgres_url:
        parser.error("--postgres-url or DATABASE_URL is required")

    migrate(args.sqlite_path, args.postgres_url)
