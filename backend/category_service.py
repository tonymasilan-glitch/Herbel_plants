"""Database service for health categories and category-filtered plant queries."""

from pathlib import Path
from typing import Dict, List, Optional

from backend.plant_service import _attach_categories
from database.db_connection import get_db_connection


def get_all_categories(db_path: Optional[Path] = None) -> List[Dict]:
    """Return all categories along with the number of medicinal plants in each."""
    with get_db_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT c.category_id,
                   c.category_name,
                   c.description,
                   COUNT(pc.plant_id) AS plant_count
            FROM categories c
            LEFT JOIN plant_categories pc ON pc.category_id = c.category_id
            GROUP BY c.category_id, c.category_name, c.description
            ORDER BY c.category_id ASC
            """
        ).fetchall()
        return [dict(row) for row in rows]


def get_plants_by_category(
    category_id: int, db_path: Optional[Path] = None
) -> Optional[Dict]:
    """Return category details and all medicinal plants associated with that category."""
    with get_db_connection(db_path) as conn:
        cat_row = conn.execute(
            """
            SELECT category_id, category_name, description
            FROM categories
            WHERE category_id = ?
            """,
            (category_id,),
        ).fetchone()

        if cat_row is None:
            return None

        plant_rows = conn.execute(
            """
            SELECT p.plant_id, p.plant_name, p.scientific_name, p.local_names,
                   p.description, p.medicinal_uses, p.image_path, p.created_at
            FROM plants p
            JOIN plant_categories pc ON pc.plant_id = p.plant_id
            WHERE pc.category_id = ?
            ORDER BY p.plant_name ASC
            """,
            (category_id,),
        ).fetchall()

        plants = _attach_categories(conn, [dict(r) for r in plant_rows])
        category_info = dict(cat_row)
        category_info["plant_count"] = len(plants)

        return {
            "category": category_info,
            "plants": plants,
        }
