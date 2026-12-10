"""Database service for retrieving and searching medicinal plant records."""

from pathlib import Path
from typing import Dict, List, Optional

from database.db_connection import get_db_connection


def _attach_categories(conn, plants: List[Dict]) -> List[Dict]:
    """Attach a list of category objects to each plant dictionary."""
    if not plants:
        return plants

    plant_ids = [p["plant_id"] for p in plants]
    placeholders = ",".join("?" for _ in plant_ids)
    rows = conn.execute(
        f"""
        SELECT pc.plant_id, c.category_id, c.category_name
        FROM plant_categories pc
        JOIN categories c ON c.category_id = pc.category_id
        WHERE pc.plant_id IN ({placeholders})
        ORDER BY c.category_name ASC
        """,
        plant_ids,
    ).fetchall()

    by_plant: Dict[int, List[Dict]] = {pid: [] for pid in plant_ids}
    for row in rows:
        by_plant[row["plant_id"]].append(
            {
                "category_id": row["category_id"],
                "category_name": row["category_name"],
            }
        )

    for plant in plants:
        plant["categories"] = by_plant.get(plant["plant_id"], [])

    return plants


def get_all_plants(
    featured: bool = False,
    recent_limit: Optional[int] = None,
    db_path: Optional[Path] = None,
) -> List[Dict]:
    """Return medicinal plants ordered alphabetically, or a featured/recent subset."""
    with get_db_connection(db_path) as conn:
        if featured:
            rows = conn.execute(
                """
                SELECT plant_id, plant_name, scientific_name, local_names,
                       description, medicinal_uses, image_path, created_at
                FROM plants
                ORDER BY plant_id ASC
                LIMIT 6
                """
            ).fetchall()
        elif recent_limit is not None:
            safe_limit = max(1, min(recent_limit, 20))
            rows = conn.execute(
                """
                SELECT plant_id, plant_name, scientific_name, local_names,
                       description, medicinal_uses, image_path, created_at
                FROM plants
                ORDER BY plant_id DESC
                LIMIT ?
                """,
                (safe_limit,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT plant_id, plant_name, scientific_name, local_names,
                       description, medicinal_uses, image_path, created_at
                FROM plants
                ORDER BY plant_name ASC
                """
            ).fetchall()

        plants = [dict(row) for row in rows]
        return _attach_categories(conn, plants)


def get_plant_by_id(plant_id: int, db_path: Optional[Path] = None) -> Optional[Dict]:
    """Return full details, categories, and images for a single medicinal plant."""
    with get_db_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT plant_id, plant_name, scientific_name, local_names,
                   description, medicinal_uses, traditional_applications,
                   health_benefits, precautions, image_path, source_reference,
                   created_at
            FROM plants
            WHERE plant_id = ?
            """,
            (plant_id,),
        ).fetchone()

        if row is None:
            return None

        plant = dict(row)

        cat_rows = conn.execute(
            """
            SELECT c.category_id, c.category_name, c.description
            FROM categories c
            JOIN plant_categories pc ON pc.category_id = c.category_id
            WHERE pc.plant_id = ?
            ORDER BY c.category_name ASC
            """,
            (plant_id,),
        ).fetchall()
        plant["categories"] = [dict(c) for c in cat_rows]

        img_rows = conn.execute(
            """
            SELECT image_id, image_path, image_description
            FROM plant_images
            WHERE plant_id = ?
            ORDER BY image_id ASC
            """,
            (plant_id,),
        ).fetchall()
        plant["images"] = [dict(img) for img in img_rows]

        return plant


def search_plants(query: str, db_path: Optional[Path] = None) -> List[Dict]:
    """
    Case-insensitive search across plant_name, scientific_name, local_names,
    medicinal_uses, and health_benefits using parameterized SQLite LIKE queries.
    """
    cleaned = " ".join((query or "").strip().split())
    if not cleaned:
        return get_all_plants(db_path=db_path)

    pattern = f"%{cleaned.lower()}%"
    with get_db_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT plant_id, plant_name, scientific_name, local_names,
                   description, medicinal_uses, health_benefits, image_path, created_at
            FROM plants
            WHERE LOWER(plant_name) LIKE ?
               OR LOWER(scientific_name) LIKE ?
               OR LOWER(local_names) LIKE ?
               OR LOWER(medicinal_uses) LIKE ?
               OR LOWER(health_benefits) LIKE ?
            ORDER BY
                CASE
                    WHEN LOWER(plant_name) LIKE ? THEN 1
                    WHEN LOWER(scientific_name) LIKE ? THEN 2
                    WHEN LOWER(local_names) LIKE ? THEN 3
                    ELSE 4
                END,
                plant_name ASC
            """,
            (pattern, pattern, pattern, pattern, pattern, pattern, pattern, pattern),
        ).fetchall()

        plants = [dict(row) for row in rows]
        return _attach_categories(conn, plants)
