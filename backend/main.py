"""Run the Student Registration API using only Python's standard library."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from api import MAX_BODY_BYTES, StudentAPI
from database import Database
from service import StudentService

BASE_DIR = Path(__file__).resolve().parent


def load_local_env():
    """Load simple KEY=VALUE settings from backend/.env without extra packages.

    Values already present in the process environment take precedence.
    """
    env_file = BASE_DIR / ".env"
    if not env_file.is_file():
        return
    for raw_line in env_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip()
        if value and value[0:1] in ("\"", "'") and value[-1:] == value[0:1]:
            value = value[1:-1]
        if key:
            os.environ.setdefault(key, value)


def load_role_keys():
    """Read role keys from environment variables; never hard-code credentials."""
    return {
        "student": os.getenv("STUDENT_REGISTRATION_KEY", ""),
        "registrar": os.getenv("REGISTRAR_KEY", ""),
        "teacher": os.getenv("TEACHER_KEY", ""),
    }


def create_api():
    load_local_env()
    database_path = os.getenv("SQLITE_PATH", str(BASE_DIR / "students.db"))
    database = Database(database_path)
    service = StudentService(database)
    export_path = os.getenv("EXPORT_FILE", str(BASE_DIR / "exports" / "students_export.txt"))
    return StudentAPI(service, load_role_keys(), export_path)


class APIRequestHandler(BaseHTTPRequestHandler):
    server_version = "StudentRegistrationHTTP/1.0"
    api = None

    def _cors_headers(self):
        configured = os.getenv("FRONTEND_ORIGIN", "http://127.0.0.1:5173,http://localhost:5173")
        allowed = [item.strip() for item in configured.split(",") if item.strip()]
        origin = self.headers.get("Origin", "")
        if "*" in allowed:
            self.send_header("Access-Control-Allow-Origin", "*")
        elif origin in allowed:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Access-Control-Max-Age", "600")

    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self._cors_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors_headers()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _handle(self):
        try:
            length_text = self.headers.get("Content-Length", "0")
            length = int(length_text)
            if length < 0 or length > MAX_BODY_BYTES:
                self._send_json({"success": False, "error": "Request body is too large.", "message": "Request body is too large."}, 413)
                return
            body = self.rfile.read(length) if length else b""
            data, status = self.api.dispatch(self.command, self.path, self.headers, body)
            self._send_json(data, status)
        except (ValueError, OverflowError):
            self._send_json({"success": False, "error": "Invalid Content-Length header.", "message": "Invalid Content-Length header."}, 400)

    def do_GET(self): self._handle()
    def do_POST(self): self._handle()
    def do_PUT(self): self._handle()
    def do_PATCH(self): self._handle()
    def do_DELETE(self): self._handle()

    def log_message(self, fmt, *args):
        # Keep normal access logging, but do not log request bodies or credentials.
        super().log_message(fmt, *args)


def run_server():
    api = create_api()
    handler = type("ConfiguredAPIRequestHandler", (APIRequestHandler,), {"api": api})
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "5000"))
    server = ThreadingHTTPServer((host, port), handler)
    print(f"Student Registration API running at http://{host}:{port}")
    print("Press Ctrl+C to stop the server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server...")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
