"""Database service for storing and retrieving user feedback submissions."""

from pathlib import Path
from typing import Dict, List, Optional

from database.db_connection import get_db_connection


def save_feedback(
    user_name: str,
    email: str,
    subject: str,
    message: str,
    db_path: Optional[Path] = None,
) -> Dict:
    """Insert a validated feedback record into SQLite and return the stored metadata."""
    with get_db_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO feedback (user_name, email, subject, message)
            VALUES (?, ?, ?, ?)
            """,
            (user_name, email, subject, message),
        )
        feedback_id = cursor.lastrowid
        row = conn.execute(
            """
            SELECT feedback_id, user_name, email, subject, message, created_at
            FROM feedback
            WHERE feedback_id = ?
            """,
            (feedback_id,),
        ).fetchone()
        return dict(row)


def get_recent_feedback(limit: int = 20, db_path: Optional[Path] = None) -> List[Dict]:
    """Retrieve recent feedback entries (primarily for verification and testing)."""
    safe_limit = max(1, min(limit, 100))
    with get_db_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT feedback_id, user_name, email, subject, message, created_at
            FROM feedback
            ORDER BY feedback_id DESC
            LIMIT ?
            """,
            (safe_limit,),
        ).fetchall()
        return [dict(row) for row in rows]
