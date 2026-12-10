"""
Local HTTP Server for the Digital Archive of Indian Medicinal Plants.

Note: Python's built-in http.server is intended for educational and local
development use only. It is not hardened for public internet production
deployments without a reverse proxy and WSGI/ASGI server.
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional

from backend.routes import handle_get_request, handle_post_request
from backend.utils import send_error_json
from config import SERVER_HOST, SERVER_PORT
from database.database_init import initialize_database


class MedicinalPlantRequestHandler(BaseHTTPRequestHandler):
    """Custom HTTP request handler supporting GET and POST endpoints."""

    server_version = "MedicinalPlantArchive/1.0"

    def do_GET(self) -> None:
        handle_get_request(self)

    def do_POST(self) -> None:
        handle_post_request(self)

    def do_PUT(self) -> None:
        send_error_json(self, 405, "Method Not Allowed.")

    def do_DELETE(self) -> None:
        send_error_json(self, 405, "Method Not Allowed.")

    def do_PATCH(self) -> None:
        send_error_json(self, 405, "Method Not Allowed.")

    def log_message(self, format_str: str, *args) -> None:
        """Keep terminal logs clean and readable."""
        if getattr(self.server, "quiet", False):
            return
        print(f"[{self.log_date_time_string()}] {self.address_string()} - {format_str % args}")


def create_server(
    host: str = SERVER_HOST,
    port: int = SERVER_PORT,
    db_path: Optional[Path] = None,
    quiet: bool = False,
) -> ThreadingHTTPServer:
    """Create a configured ThreadingHTTPServer instance."""
    httpd = ThreadingHTTPServer((host, port), MedicinalPlantRequestHandler)
    httpd.db_path = db_path
    httpd.quiet = quiet
    return httpd


def run_server(host: str = SERVER_HOST, port: int = SERVER_PORT) -> None:
    """Auto-initialize database/assets and start the local development server."""
    summary = initialize_database()
    print("=" * 64)
    print(" Digital Archive of Indian Medicinal Plants")
    print("=" * 64)
    print(f" Database ready : {summary['plants_count']} plants, {summary['categories_count']} categories")
    print(f" Server address : http://{host}:{port}")
    print(" Press Ctrl+C to stop the server.")
    print("=" * 64)

    httpd = create_server(host=host, port=port)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server cleanly...")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    run_server()
