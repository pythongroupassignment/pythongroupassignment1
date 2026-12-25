<<<<<<< HEAD
import json
import secrets
import subprocess
import shutil
from pathlib import Path

from flask import Flask
from flask_cors import CORS
from database import Database
from services import StudentService
from api import create_api


ROOT = Path(__file__).resolve().parent
CONFIG_FILE = ROOT / "role_keys.json"


def load_or_create_role_keys():
    """Create role keys on first run and save them locally."""
    if CONFIG_FILE.exists():
        try:
            keys = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            if all(keys.get(role) for role in ("student", "registrar", "teacher")):
                return keys
        except (json.JSONDecodeError, OSError):
            pass

    keys = {
        "student": secrets.token_urlsafe(18),
        "registrar": secrets.token_urlsafe(18),
        "teacher": secrets.token_urlsafe(18),
    }
    CONFIG_FILE.write_text(json.dumps(keys, indent=4), encoding="utf-8")
    print("\\nNew role keys created. Keep this file private:")
    for role, key in keys.items():
        print(f"{role.upper()} KEY: {key}")
    print(f"Keys are saved in: {CONFIG_FILE}\\n")
    return keys


def create_app(role_keys):
    app = Flask(__name__)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    database = Database(ROOT / "students.db")
    service = StudentService(database)
    app.register_blueprint(create_api(service, role_keys), url_prefix="/api")

    @app.get("/")
    def health():
        return {"success": True, "message": "Student Registration API is running."}

    return app


def start_frontend_if_present():
    """Starts ../frontend if its package.json exists; backend still runs without it."""
    frontend = ROOT / "frontend"
    if not (frontend / "package.json").is_file():
        print("Frontend folder not found. Starting backend only.")
        return None

    npm = shutil.which("npm")
    if not npm:
        print("npm was not found. Starting backend only.")
        return None

    return subprocess.Popen([npm, "run", "dev"], cwd=frontend)


def main():
    role_keys = load_or_create_role_keys()
    app = create_app(role_keys)
    frontend_process = start_frontend_if_present()

    print("Backend: http://127.0.0.1:5000")
    if frontend_process:
        print("React frontend should be available at http://localhost:5173")

    try:
        app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
    finally:
        if frontend_process and frontend_process.poll() is None:
            frontend_process.terminate()
            frontend_process.wait(timeout=10)

=======
import tkinter as tk
from tkinter import messagebox
from database import Database
from services import StudentService
from gui import StudentApp

def main():
    root = tk.Tk()
    try:
        service = StudentService(Database())
        StudentApp(root, service)
    except Exception as error:
        messagebox.showerror("Startup error", str(error))
        root.destroy()
        return
    root.mainloop()
>>>>>>> origin/main

if __name__ == "__main__":
    main()
