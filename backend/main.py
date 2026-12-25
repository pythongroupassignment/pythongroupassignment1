import os
from pathlib import Path

from flask import Flask
from flask_cors import CORS

from api import create_api
from database import Database
from service import StudentService


def create_app():
    app = Flask(__name__)

    frontend_origin = os.getenv("FRONTEND_ORIGIN", "*")
    CORS(app, origins=frontend_origin)

    database_path = os.getenv(
        "SQLITE_PATH",
        str(Path(__file__).parent / "students.db"),
    )

    database = Database(database_path)
    service = StudentService(database)

    role_keys = {
        "student": os.getenv("STUDENT_REGISTRATION_KEY", ""),
        "registrar": os.getenv("REGISTRAR_KEY", ""),
        "teacher": os.getenv("TEACHER_KEY", ""),
    }

    api = create_api(service, role_keys)
    app.register_blueprint(api, url_prefix="/api")

    @app.get("/")
    def home():
        return {
            "success": True,
            "message": "Student Registration System API is running.",
        }

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
