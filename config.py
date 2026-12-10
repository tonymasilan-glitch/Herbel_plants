"""Central configuration for the Digital Archive of Indian Medicinal Plants."""

from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent

# Database paths
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "database.db"
SCHEMA_PATH = DATABASE_DIR / "schema.sql"

# Frontend static asset paths
FRONTEND_DIR = BASE_DIR / "frontend"
PLANT_IMAGES_DIR = FRONTEND_DIR / "images" / "plants"

# Local development server configuration (restricted to localhost by default)
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8000

# Security and input validation limits
MAX_REQUEST_BODY_BYTES = 16 * 1024  # 16 KB max JSON payload
MAX_SEARCH_QUERY_LENGTH = 120
MAX_NAME_LENGTH = 100
MAX_EMAIL_LENGTH = 150
MAX_SUBJECT_LENGTH = 150
MAX_MESSAGE_LENGTH = 2000
MIN_MESSAGE_LENGTH = 10
