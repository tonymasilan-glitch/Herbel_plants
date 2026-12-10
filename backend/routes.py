"""HTTP request routing for API endpoints and secure static file serving."""

import re
import sqlite3
from urllib.parse import parse_qs, urlparse

from backend.category_service import get_all_categories, get_plants_by_category
from backend.feedback_service import save_feedback
from backend.plant_service import get_all_plants, get_plant_by_id, search_plants
from backend.utils import (
    read_json_body,
    resolve_safe_static_path,
    send_error_json,
    send_json_response,
    serve_static_file,
)
from backend.validation import (
    normalize_search_query,
    parse_positive_int,
    validate_feedback_payload,
)

PLANT_DETAIL_PATTERN = re.compile(r"^/api/plants/([^/]+)$")
CATEGORY_PLANTS_PATTERN = re.compile(r"^/api/categories/([^/]+)/plants$")


def handle_get_request(handler) -> None:
    """Dispatch GET requests to JSON API handlers or static frontend files."""
    parsed = urlparse(handler.path)
    path = parsed.path
    query_params = parse_qs(parsed.query)

    try:
        # 1. GET /api/plants
        if path == "/api/plants":
            featured = query_params.get("featured", [""])[0].lower() == "true"
            recent_raw = query_params.get("recent", [""])[0]
            recent_limit = parse_positive_int(recent_raw) if recent_raw else None
            plants = get_all_plants(
                featured=featured,
                recent_limit=recent_limit,
                db_path=getattr(handler.server, "db_path", None),
            )
            send_json_response(
                handler, 200, {"status": "success", "count": len(plants), "plants": plants}
            )
            return

        # 2. GET /api/plants/<plant_id>
        plant_match = PLANT_DETAIL_PATTERN.match(path)
        if plant_match:
            plant_id = parse_positive_int(plant_match.group(1))
            if plant_id is None:
                send_error_json(handler, 400, "Invalid plant ID. Expected a positive integer.")
                return
            plant = get_plant_by_id(
                plant_id, db_path=getattr(handler.server, "db_path", None)
            )
            if plant is None:
                send_error_json(handler, 404, "Medicinal plant not found.")
                return
            send_json_response(handler, 200, {"status": "success", "plant": plant})
            return

        # 3. GET /api/categories
        if path == "/api/categories":
            categories = get_all_categories(
                db_path=getattr(handler.server, "db_path", None)
            )
            send_json_response(
                handler,
                200,
                {"status": "success", "count": len(categories), "categories": categories},
            )
            return

        # 4. GET /api/categories/<category_id>/plants
        cat_match = CATEGORY_PLANTS_PATTERN.match(path)
        if cat_match:
            category_id = parse_positive_int(cat_match.group(1))
            if category_id is None:
                send_error_json(handler, 400, "Invalid category ID. Expected a positive integer.")
                return
            result = get_plants_by_category(
                category_id, db_path=getattr(handler.server, "db_path", None)
            )
            if result is None:
                send_error_json(handler, 404, "Category not found.")
                return
            send_json_response(
                handler,
                200,
                {
                    "status": "success",
                    "category": result["category"],
                    "count": len(result["plants"]),
                    "plants": result["plants"],
                },
            )
            return

        # 5. GET /api/search?q=<search_query>
        if path == "/api/search":
            raw_q = query_params.get("q", [""])[0]
            cleaned_q, err = normalize_search_query(raw_q)
            if err:
                send_error_json(handler, 400, err)
                return
            plants = search_plants(
                cleaned_q, db_path=getattr(handler.server, "db_path", None)
            )
            send_json_response(
                handler,
                200,
                {
                    "status": "success",
                    "query": cleaned_q,
                    "count": len(plants),
                    "plants": plants,
                },
            )
            return

        # Unknown /api/* route
        if path.startswith("/api/"):
            send_error_json(handler, 404, "API endpoint not found.")
            return

        # 6. Static frontend files (HTML, CSS, JS, images)
        static_file = resolve_safe_static_path(path)
        if static_file is not None:
            serve_static_file(handler, static_file)
            return

        send_error_json(handler, 404, "Requested resource not found.")

    except sqlite3.Error:
        # Never expose raw database errors or schema details to clients
        send_error_json(handler, 500, "A database error occurred while processing your request.")
    except Exception:
        send_error_json(handler, 500, "An unexpected server error occurred.")


def handle_post_request(handler) -> None:
    """Dispatch POST requests (currently limited to /api/feedback)."""
    parsed = urlparse(handler.path)
    path = parsed.path

    try:
        if path == "/api/feedback":
            body, read_error = read_json_body(handler)
            if read_error:
                send_error_json(handler, 400, read_error)
                return

            cleaned, validation_errors = validate_feedback_payload(body)
            if validation_errors:
                send_error_json(
                    handler,
                    400,
                    "Please correct the highlighted form fields.",
                    details=validation_errors,
                )
                return

            saved = save_feedback(
                user_name=cleaned["user_name"],
                email=cleaned["email"],
                subject=cleaned["subject"],
                message=cleaned["message"],
                db_path=getattr(handler.server, "db_path", None),
            )
            send_json_response(
                handler,
                201,
                {
                    "status": "success",
                    "message": "Thank you! Your feedback has been received and saved.",
                    "feedback": {
                        "feedback_id": saved["feedback_id"],
                        "created_at": saved["created_at"],
                    },
                },
            )
            return

        send_error_json(handler, 404, "POST endpoint not found.")

    except sqlite3.Error:
        send_error_json(handler, 500, "Unable to save feedback due to a database error.")
    except Exception:
        send_error_json(handler, 500, "An unexpected server error occurred.")
