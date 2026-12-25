
import os
from pathlib import Path

from flask import Flask
from flask_cors import CORS

from database import Database
from service import StudentService
from api import create_api


def create_app():
    # Create Flask application
    app = Flask(__name__)

    # Allow requests from the React frontend
    frontend_origin = os.getenv("FRONTEND_ORIGIN", "*")
    CORS(app, origins=frontend_origin)

    # Configure database location
    database_path = os.getenv(
        "SQLITE_PATH",
        str(Path(__file__).parent / "students.db")
    )

    # Initialize database and student service
    database = Database(database_path)
    service = StudentService(database)

    # Load role keys from environment variables
    role_keys = {
        "student": os.getenv("STUDENT_REGISTRATION_KEY", ""),
        "registrar": os.getenv("REGISTRAR_KEY", ""),
        "teacher": os.getenv("TEACHER_KEY", "")
    }

    # Register API routes
    api = create_api(service, role_keys)
    app.register_blueprint(api, url_prefix="/api")

    @app.get("/")
    def home():
        return {
            "success": True,
            "message": "Student Registration System API is running."
        }

    return app


# Create the application
app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
