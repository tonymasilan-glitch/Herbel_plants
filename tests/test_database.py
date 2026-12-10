"""Unit tests for SQLite schema, idempotent seeding, and relational integrity."""

from pathlib import Path
import sqlite3
import tempfile
import unittest

from database.database_init import initialize_database
from database.db_connection import get_db_connection


class TestDatabaseLayer(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_db = Path(self.temp_dir.name) / "test_archive.db"
        self.test_images = Path(self.temp_dir.name) / "plants"
        self.summary = initialize_database(
            db_path=self.test_db,
            images_dir=self.test_images,
            generate_assets=True,
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_initial_seed_counts(self):
        self.assertEqual(self.summary["categories_count"], 7)
        self.assertEqual(self.summary["plants_count"], 20)
        self.assertGreaterEqual(self.summary["category_links_count"], 20)
        self.assertEqual(self.summary["svg_assets_created"], 20)

    def test_idempotent_reinitialization_prevents_duplicates(self):
        second_run = initialize_database(
            db_path=self.test_db,
            images_dir=self.test_images,
            generate_assets=True,
        )
        self.assertEqual(second_run["categories_count"], 7)
        self.assertEqual(second_run["plants_count"], 20)
        self.assertEqual(second_run["svg_assets_created"], 0)

    def test_required_tables_exist(self):
        expected = {"categories", "plants", "plant_categories", "plant_images", "feedback"}
        with get_db_connection(self.test_db) as conn:
            rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            actual = {row["name"] for row in rows}
        self.assertTrue(expected.issubset(actual))

    def test_foreign_key_constraint_enforced(self):
        with self.assertRaises(sqlite3.IntegrityError):
            with get_db_connection(self.test_db) as conn:
                conn.execute(
                    "INSERT INTO plant_categories (plant_id, category_id) VALUES (?, ?)",
                    (99999, 99999),
                )


if __name__ == "__main__":
    unittest.main()
