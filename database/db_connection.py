"""Reusable SQLite connection management with foreign-key enforcement."""

from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Iterator, Optional

from config import DATABASE_PATH


def create_connection(db_path: Optional[Path] = None) -> sqlite3.Connection:
    """Create and configure a new SQLite database connection."""
    target_path = Path(db_path) if db_path is not None else DATABASE_PATH
    target_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(target_path), timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def get_db_connection(db_path: Optional[Path] = None) -> Iterator[sqlite3.Connection]:
    """Context manager that commits on success, rolls back on error, and closes cleanly."""
    conn = create_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
