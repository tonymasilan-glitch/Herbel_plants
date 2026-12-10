"""Idempotent SQLite database initializer and botanical SVG asset generator."""

import html
from pathlib import Path
import sys
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config import DATABASE_PATH, PLANT_IMAGES_DIR, SCHEMA_PATH
from database.db_connection import get_db_connection
from database.seed_data import CATEGORIES_DATA, PLANTS_DATA


def _build_botanical_svg(plant_name: str, scientific_name: str, accent_color: str) -> str:
    """Generate a clean, herbarium-style SVG illustration for a medicinal plant."""
    safe_name = html.escape(plant_name)
    safe_sci = html.escape(scientific_name)
    safe_color = html.escape(accent_color)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 420" role="img" aria-label="{safe_name} ({safe_sci})">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F8FAF5"/>
      <stop offset="100%" stop-color="#D8E8D5"/>
    </linearGradient>
    <linearGradient id="leafGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{safe_color}"/>
      <stop offset="100%" stop-color="#1B4332"/>
    </linearGradient>
  </defs>
  <rect width="640" height="420" fill="url(#bg)"/>
  <rect x="20" y="20" width="600" height="380" rx="14" fill="none" stroke="{safe_color}" stroke-opacity="0.25" stroke-width="2"/>
  <circle cx="320" cy="175" r="108" fill="#EDE6D6" fill-opacity="0.75"/>
  <path d="M320 278 C320 215, 320 150, 320 92" stroke="{safe_color}" stroke-width="5" stroke-linecap="round" fill="none"/>
  <path d="M320 232 C272 225, 244 190, 250 156 C284 162, 312 192, 320 232 Z" fill="url(#leafGrad)" fill-opacity="0.92"/>
  <path d="M320 214 C368 206, 396 172, 390 138 C356 144, 328 174, 320 214 Z" fill="url(#leafGrad)" fill-opacity="0.88"/>
  <path d="M320 165 C284 152, 266 124, 274 98 C302 108, 316 132, 320 165 Z" fill="{safe_color}" fill-opacity="0.82"/>
  <path d="M320 148 C356 136, 374 110, 366 86 C338 96, 324 118, 320 148 Z" fill="{safe_color}" fill-opacity="0.78"/>
  <circle cx="320" cy="88" r="9" fill="#EDE6D6" stroke="{safe_color}" stroke-width="3"/>
  <text x="320" y="328" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-size="28" font-weight="700" fill="#1B4332">{safe_name}</text>
  <text x="320" y="356" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-size="16" font-style="italic" fill="#40916C">{safe_sci}</text>
  <text x="320" y="382" text-anchor="middle" font-family="system-ui, -apple-system, sans-serif" font-size="11" letter-spacing="2" fill="#26332C" fill-opacity="0.65">DIGITAL HERBARIUM SPECIMEN</text>
</svg>
"""


def generate_plant_images(images_dir: Optional[Path] = None) -> int:
    """Create botanical SVG files for any plant whose image does not yet exist."""
    target_dir = Path(images_dir) if images_dir is not None else PLANT_IMAGES_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    created_count = 0
    for plant in PLANTS_DATA:
        svg_path = target_dir / f"{plant['slug']}.svg"
        if not svg_path.exists():
            svg_content = _build_botanical_svg(
                plant["plant_name"],
                plant["scientific_name"],
                plant["accent_color"],
            )
            svg_path.write_text(svg_content, encoding="utf-8")
            created_count += 1
    return created_count


def initialize_database(
    db_path: Optional[Path] = None,
    images_dir: Optional[Path] = None,
    generate_assets: bool = True,
) -> dict:
    """Create schema and seed categories, 20 medicinal plants, and relationships idempotently."""
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")

    with get_db_connection(db_path) as conn:
        conn.executescript(schema_sql)

        for cat in CATEGORIES_DATA:
            conn.execute(
                """
                INSERT OR IGNORE INTO categories (category_name, description)
                VALUES (?, ?)
                """,
                (cat["category_name"], cat["description"]),
            )

        category_rows = conn.execute(
            "SELECT category_id, category_name FROM categories"
        ).fetchall()
        category_map = {row["category_name"]: row["category_id"] for row in category_rows}

        for plant in PLANTS_DATA:
            image_rel_path = f"images/plants/{plant['slug']}.svg"

            conn.execute(
                """
                INSERT OR IGNORE INTO plants (
                    plant_name,
                    scientific_name,
                    local_names,
                    description,
                    medicinal_uses,
                    traditional_applications,
                    health_benefits,
                    precautions,
                    image_path,
                    source_reference
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    plant["plant_name"],
                    plant["scientific_name"],
                    plant["local_names"],
                    plant["description"],
                    plant["medicinal_uses"],
                    plant["traditional_applications"],
                    plant["health_benefits"],
                    plant["precautions"],
                    image_rel_path,
                    plant["source_reference"],
                ),
            )

            plant_row = conn.execute(
                "SELECT plant_id FROM plants WHERE scientific_name = ?",
                (plant["scientific_name"],),
            ).fetchone()
            plant_id = plant_row["plant_id"]

            for cat_name in plant["categories"]:
                category_id = category_map.get(cat_name)
                if category_id is not None:
                    conn.execute(
                        """
                        INSERT OR IGNORE INTO plant_categories (plant_id, category_id)
                        VALUES (?, ?)
                        """,
                        (plant_id, category_id),
                    )

            conn.execute(
                """
                INSERT OR IGNORE INTO plant_images (plant_id, image_path, image_description)
                VALUES (?, ?, ?)
                """,
                (
                    plant_id,
                    image_rel_path,
                    f"Botanical herbarium illustration of {plant['plant_name']} ({plant['scientific_name']}).",
                ),
            )

        total_categories = conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
        total_plants = conn.execute("SELECT COUNT(*) FROM plants").fetchone()[0]
        total_links = conn.execute("SELECT COUNT(*) FROM plant_categories").fetchone()[0]

    assets_created = generate_plant_images(images_dir) if generate_assets else 0

    return {
        "database_path": str(db_path or DATABASE_PATH),
        "categories_count": total_categories,
        "plants_count": total_plants,
        "category_links_count": total_links,
        "svg_assets_created": assets_created,
    }


if __name__ == "__main__":
    summary = initialize_database()
    print("Database initialized successfully:")
    print(f"  Path:           {summary['database_path']}")
    print(f"  Categories:     {summary['categories_count']}")
    print(f"  Plants:         {summary['plants_count']}")
    print(f"  Category Links: {summary['category_links_count']}")
    print(f"  SVGs Generated: {summary['svg_assets_created']}")
