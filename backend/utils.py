"""HTTP response helpers, JSON parsing, and safe static file resolution."""

import json
import mimetypes
from pathlib import Path
from typing import Any, Optional, Tuple
from urllib.parse import unquote

from config import FRONTEND_DIR, MAX_REQUEST_BODY_BYTES

# Ensure SVG and modern web MIME types are registered consistently across OSes
mimetypes.add_type("image/svg+xml", ".svg")
mimetypes.add_type("application/javascript; charset=utf-8", ".js")
mimetypes.add_type("text/css; charset=utf-8", ".css")
mimetypes.add_type("text/html; charset=utf-8", ".html")


def send_json_response(handler, status_code: int, payload: Any) -> None:
    """Serialize payload as UTF-8 JSON and send with security headers."""
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status_code)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("X-Content-Type-Options", "nosniff")
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def send_error_json(handler, status_code: int, message: str, details: Optional[dict] = None) -> None:
    """Return a structured JSON error without exposing internal stack traces."""
    payload = {"status": "error", "message": message}
    if details:
        payload["errors"] = details
    send_json_response(handler, status_code, payload)


def read_json_body(handler) -> Tuple[Optional[dict], Optional[str]]:
    """Safely read and parse a JSON request body with size bounds."""
    content_length_raw = handler.headers.get("Content-Length")
    if content_length_raw is None:
        return None, "Missing Content-Length header."

    try:
        content_length = int(content_length_raw)
    except ValueError:
        return None, "Invalid Content-Length header."

    if content_length <= 0:
        return None, "Request body cannot be empty."

    if content_length > MAX_REQUEST_BODY_BYTES:
        return None, "Request payload exceeds the maximum allowed size."

    raw_bytes = handler.rfile.read(content_length)
    try:
        data = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, "Invalid JSON request body."

    if not isinstance(data, dict):
        return None, "JSON payload must be an object."

    return data, None


def resolve_safe_static_path(url_path: str, frontend_root: Optional[Path] = None) -> Optional[Path]:
    """
    Resolve a URL path to a file strictly inside frontend_root.
    Blocks directory traversal attempts (e.g., '../', encoded dots, null bytes).
    """
    root = (frontend_root or FRONTEND_DIR).resolve()
    decoded = unquote(url_path)

    if "\x00" in decoded:
        return None

    rel_path = decoded.lstrip("/")
    if rel_path == "":
        rel_path = "index.html"

    candidate = (root / rel_path).resolve()

    # Ensure resolved path is strictly inside the frontend directory
    try:
        candidate.relative_to(root)
    except ValueError:
        return None

    if candidate.is_file():
        return candidate

    return None


def serve_static_file(handler, file_path: Path) -> None:
    """Stream a validated static file with an accurate MIME type."""
    mime_type, _ = mimetypes.guess_type(str(file_path))
    if not mime_type:
        mime_type = "application/octet-stream"
    elif mime_type.startswith("text/") and "charset=" not in mime_type:
        mime_type = f"{mime_type}; charset=utf-8"

    content = file_path.read_bytes()
    handler.send_response(200)
    handler.send_header("Content-Type", mime_type)
    handler.send_header("Content-Length", str(len(content)))
    handler.send_header("X-Content-Type-Options", "nosniff")
    handler.end_headers()
    handler.wfile.write(content)
