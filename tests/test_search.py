"""Unit tests for plant search, plant details, and category filtering."""

from pathlib import Path
import tempfile
import unittest

from backend.category_service import get_all_categories, get_plants_by_category
from backend.plant_service import get_plant_by_id, search_plants
from database.database_init import initialize_database


class TestSearchAndCategories(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_db = Path(self.temp_dir.name) / "test_search.db"
        initialize_database(db_path=self.test_db, generate_assets=False)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_search_by_common_name_case_insensitive_and_trimmed(self):
        results = search_plants("   tUlSi   ", db_path=self.test_db)
        names = [p["plant_name"] for p in results]
        self.assertIn("Tulsi", names)

    def test_search_by_scientific_name(self):
        results = search_plants("Curcuma longa", db_path=self.test_db)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["plant_name"], "Turmeric")

    def test_search_by_local_name(self):
        results = search_plants("Manjal", db_path=self.test_db)
        self.assertEqual(results[0]["plant_name"], "Turmeric")

    def test_search_by_medicinal_use(self):
        results = search_plants("sunburn", db_path=self.test_db)
        names = [p["plant_name"] for p in results]
        self.assertIn("Aloe Vera", names)

    def test_search_unavailable_plant_returns_empty(self):
        results = search_plants("NonExistentPlantXYZ123", db_path=self.test_db)
        self.assertEqual(results, [])

    def test_categories_and_filtering(self):
        categories = get_all_categories(db_path=self.test_db)
        self.assertEqual(len(categories), 7)
        for cat in categories:
            self.assertGreater(cat["plant_count"], 0)
            filtered = get_plants_by_category(cat["category_id"], db_path=self.test_db)
            self.assertEqual(len(filtered["plants"]), cat["plant_count"])

    def test_invalid_plant_id_returns_none(self):
        self.assertIsNone(get_plant_by_id(99999, db_path=self.test_db))


if __name__ == "__main__":
    unittest.main()
