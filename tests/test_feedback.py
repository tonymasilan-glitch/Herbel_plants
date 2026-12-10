"""Unit and HTTP integration tests for feedback validation, storage, and security."""

import json
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

from backend.feedback_service import get_recent_feedback
from backend.validation import validate_feedback_payload
from database.database_init import initialize_database
from server import create_server


class TestFeedbackAndHttpApi(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_db = Path(self.temp_dir.name) / "test_feedback.db"
        initialize_database(db_path=self.test_db, generate_assets=False)

        self.server = create_server(host="127.0.0.1", port=0, db_path=self.test_db, quiet=True)
        self.port = self.server.server_address[1]
        self.base_url = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp_dir.cleanup()

    def _post_json(self, path: str, payload: dict):
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read().decode("utf-8"))

    def test_valid_feedback_submission_persists_to_sqlite(self):
        status, body = self._post_json(
            "/api/feedback",
            {
                "user_name": "Karthik Rajan",
                "email": "karthik@example.com",
                "subject": "Add Gotu Kola",
                "message": "Please consider adding Centella asiatica (Vallarai) to the archive.",
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(body["status"], "success")

        rows = get_recent_feedback(db_path=self.test_db)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["user_name"], "Karthik Rajan")
        self.assertIsNotNone(rows[0]["created_at"])

    def test_invalid_email_rejected(self):
        status, body = self._post_json(
            "/api/feedback",
            {
                "user_name": "Karthik Rajan",
                "email": "not-an-email",
                "subject": "Test Subject",
                "message": "This message is long enough to pass length validation.",
            },
        )
        self.assertEqual(status, 400)
        self.assertIn("email", body.get("errors", {}))

    def test_empty_fields_rejected(self):
        cleaned, errors = validate_feedback_payload(
            {"user_name": "", "email": "", "subject": "", "message": ""}
        )
        self.assertIsNone(cleaned)
        self.assertEqual(set(errors.keys()), {"user_name", "email", "subject", "message"})

    def test_directory_traversal_blocked(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(f"{self.base_url}/../../config.py")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
