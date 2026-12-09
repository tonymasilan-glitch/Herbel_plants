# Digital Archive of Indian Medicinal Plants

A complete, three-layer web application built strictly with **Pure Python (Standard Library)**, **SQLite**, **HTML5**, **CSS3**, and **Vanilla JavaScript** — with zero third-party frameworks or external packages.

---

## System Architecture

```text
Browser (HTML5 / CSS3 / Vanilla JS)
        │  HTTP GET & POST (JSON + Static Assets)
        ▼
Python Standard Library HTTP Server (server.py → backend/routes.py)
        │  Validation & Service Layer (plant_service, category_service, feedback_service)
        ▼
SQLite Relational Database (database/database.db via sqlite3)
```

### Key Features (All 6 Modules)

1. **Home Page (`index.html`)** — Botanical hero section, live archive statistics, quick search bar, featured plants, popular categories, recently added plants, and project overview.
2. **Plant Information Module (`plants.html`, `plant-details.html`)** — 20 unique Indian medicinal plants with scientific names, regional Indian names, descriptions, medicinal uses, traditional applications, scientific context, safety precautions, references, and botanical SVG herbarium illustrations.
3. **Search Module (`search.html`)** — Live, debounced, case-insensitive SQLite search across common names, scientific names, local names, medicinal uses, and health benefits, with clear/reset support.
4. **Category Module (`categories.html`)** — 7 health-related categories (`Digestive Health`, `Respiratory Health`, `Skin Care`, `Immunity and General Wellness`, `Hair Care`, `Oral Health`, `Wound Care`) with live plant counts and many-to-many relational filtering.
5. **User Guide Module (`user-guide.html`)** — Navigation guide, distinction between traditional uses and scientific evidence, safety precautions, and a clear educational medical disclaimer.
6. **Contact & Feedback Module (`contact.html`)** — Client-side and server-side validated feedback form storing submissions with timestamps in SQLite.

---

## Database Schema (`database/schema.sql`)

| Table | Purpose |
| :--- | :--- |
| `categories` | Health-related categories (`category_id`, `category_name`, `description`) |
| `plants` | 20 unique medicinal plant monographs (`plant_id`, `plant_name`, `scientific_name`, `local_names`, etc.) |
| `plant_categories` | Many-to-many join table linking plants to one or more health categories |
| `plant_images` | Specimen image metadata linked via foreign key to `plants` |
| `feedback` | Validated user feedback submissions with automatic `created_at` timestamps |

---

## REST API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Serves the Home page (`frontend/index.html`) |
| `GET` | `/api/plants` | Lists all plants (supports `?featured=true` and `?recent=6`) |
| `GET` | `/api/plants/<plant_id>` | Returns full monograph, categories, and images for one plant |
| `GET` | `/api/categories` | Lists all categories with plant counts |
| `GET` | `/api/categories/<category_id>/plants` | Lists all plants belonging to a category |
| `GET` | `/api/search?q=<query>` | Case-insensitive live search across 5 plant fields |
| `POST` | `/api/feedback` | Validates and stores contact form feedback in SQLite |

---

## Installation & Execution Instructions

No third-party Python packages are required (`requirements.txt` has zero external dependencies).

1. **Extract the ZIP file** and open the `Digital-Medicinal-Plant-Archive` folder in Visual Studio Code.
2. **Verify Python 3.10+**:
   ```bash
   python --version
   ```
3. **Initialize the SQLite database & botanical SVGs** (also runs automatically on server startup):
   ```bash
   python database/database_init.py
   ```
4. **Start the local HTTP server**:
   ```bash
   python server.py
   ```
5. **Open in Google Chrome**:
   ```text
   http://127.0.0.1:8000
   ```

---

## Running Automated Tests

Run all unit and HTTP integration tests from the project root:

```bash
python -m unittest discover -s tests -v
```

---

## Security & Deployment Limitations

- **Implemented Protections:** Parameterized SQLite queries (prevents SQL injection), strict server-side input validation, `escapeHtml()` output encoding on the frontend (prevents XSS), directory traversal blocking in `resolve_safe_static_path()`, HTTP method restrictions (`405 Method Not Allowed`), payload size limits, and sanitized error messages.
- **Educational Scope Notice:** Python's built-in `http.server` (`ThreadingHTTPServer`) is designed strictly for local development and academic demonstration on `127.0.0.1`. It is **not** intended for direct public internet production deployment without a hardened reverse proxy (such as Nginx) and a production WSGI/ASGI server.
- **Medical Disclaimer:** All plant information is strictly educational and is not a substitute for professional medical advice, diagnosis, or treatment.
