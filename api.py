import secrets
from flask import Blueprint, jsonify, request, g
from exceptions import (
    RegistrationError, AuthenticationError, AuthorizationError
)
from file_handler import export_students


def create_api(service, role_keys):
    api = Blueprint("api", __name__)
    sessions = {}  # In-memory tokens; users must log in again after server restart.

    def response_error(message, status):
        return jsonify({"success": False, "message": message}), status

    def require_role(*allowed_roles):
        def decorator(function):
            from functools import wraps

            @wraps(function)
            def wrapper(*args, **kwargs):
                header = request.headers.get("Authorization", "")
                token = header.removeprefix("Bearer ").strip()
                session = sessions.get(token)
                if not session:
                    return response_error("Please log in first.", 401)
                if session["role"] not in allowed_roles:
                    return response_error("You do not have permission.", 403)
                g.current_user = session
                return function(*args, **kwargs)
            return wrapper
        return decorator

    @api.errorhandler(RegistrationError)
    def handle_registration_error(error):
        return response_error(str(error), 400)

    @api.post("/auth/login")
    def login():
        data = request.get_json(silent=True) or {}
        role = str(data.get("role", "")).lower()

        if role in ("registrar", "teacher"):
            supplied_key = str(data.get("key", ""))
            expected_key = role_keys.get(role, "")
            if not expected_key or not secrets.compare_digest(supplied_key, expected_key):
                return response_error("Invalid role key.", 401)
            user_info = {"role": role}
        elif role == "student":
            student = service.authenticate_student(
                data.get("student_id"), data.get("password")
            )
            if student is None:
                return response_error("Invalid student ID or password.", 401)
            user_info = {"role": "student", "student_id": student.student_id}
        else:
            return response_error("Choose student, registrar, or teacher.", 400)

        token = secrets.token_urlsafe(32)
        sessions[token] = user_info
        return jsonify({"success": True, "token": token, "user": user_info})

    @api.post("/auth/logout")
    def logout():
        token = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
        sessions.pop(token, None)
        return jsonify({"success": True, "message": "Logged out."})

    @api.post("/students/register")
    def student_self_register():
        data = request.get_json(silent=True) or {}
        key = str(data.get("registration_key", ""))
        expected = role_keys.get("student", "")
        if not expected or not secrets.compare_digest(key, expected):
            return response_error("Invalid student registration key.", 401)
        student = service.create_student(data, data.get("password"))
        return jsonify({"success": True, "student": student.to_dict()}), 201

    @api.post("/registrar/students")
    @require_role("registrar")
    def registrar_create_student():
        data = request.get_json(silent=True) or {}
        student = service.create_student(data, data.get("password"))
        return jsonify({"success": True, "student": student.to_dict()}), 201

    @api.get("/registrar/students")
    @require_role("registrar", "teacher")
    def list_students():
        return jsonify({
            "success": True,
            "students": [s.to_dict() for s in service.list_students()]
        })

    @api.put("/registrar/students/<student_id>")
    @require_role("registrar")
    def edit_student(student_id):
        data = request.get_json(silent=True) or {}
        student = service.update_student(student_id, data)
        return jsonify({"success": True, "student": student.to_dict()})

    @api.delete("/registrar/students/<student_id>")
    @require_role("registrar")
    def delete_student(student_id):
        service.delete_student(student_id)
        return jsonify({"success": True, "message": "Student deleted."})

    @api.patch("/teacher/students/<student_id>/cgpa")
    @require_role("teacher")
    def change_cgpa(student_id):
        data = request.get_json(silent=True) or {}
        student = service.update_cgpa(student_id, data.get("cgpa"))
        return jsonify({"success": True, "student": student.to_dict()})

    @api.get("/student/me")
    @require_role("student")
    def student_me():
        student = service.get_student(g.current_user["student_id"])
        return jsonify({"success": True, "student": student.to_dict()})

    @api.get("/teacher/students/<student_id>")
    @require_role("teacher", "registrar")
    def get_student(student_id):
        student = service.get_student(student_id)
        return jsonify({"success": True, "student": student.to_dict()})

    @api.post("/teacher/export")
    @require_role("teacher")
    def export():
        path = export_students(service.list_students())
        return jsonify({"success": True, "message": "Export completed.", "file": path})

    return api
