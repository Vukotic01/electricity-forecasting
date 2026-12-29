"""Postgres connection and schema management."""

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import psycopg

from forecasting.config import get_settings

SQL_DIR = Path(__file__).resolve().parents[2] / "sql"


def _dsn() -> str:
    settings = get_settings()
    return (
        f"host={settings.postgres_host} port={settings.postgres_port} "
        f"dbname={settings.postgres_db} user={settings.postgres_user} "
        f"password={settings.postgres_password.get_secret_value()}"
    )


@contextmanager
def connection() -> Iterator[psycopg.Connection]:
    """A committed, closed-on-exit Postgres connection; rolled back on error."""
    conn = psycopg.connect(_dsn())
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def apply_schema() -> None:
    """Run every sql/*.sql file in order. Safe to call repeatedly."""
    with connection() as conn, conn.cursor() as cur:
        for path in sorted(SQL_DIR.glob("*.sql")):
            cur.execute(path.read_text())
