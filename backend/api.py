import hmac
import secrets
from functools import wraps

from flask import Blueprint, jsonify, request

from exceptions import (
    AuthenticationError,
    AuthorizationError,
    DuplicateStudentError,
    FileStorageError,
    InvalidInputError,
    RegistrationError,
    StudentNotFoundError,
)
from file_handler import export_students


def create_api(service, role_keys):
    api = Blueprint("api", __name__)
    sessions = {}

    def error_response(message, status_code):
<<<<<<< HEAD
        return jsonify({
            "success": False,
            "error": message,
            "message": message,
        }), status_code
=======
        return jsonify({"success": False, "error": message, "message": message}), status_code
>>>>>>> 9c522c827c2e7bb4f6305f6e7357406792627bc1

    def get_session():
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return None
        token = auth_header.split(" ", 1)[1].strip()
        return sessions.get(token)

    def require_roles(*allowed_roles):
        def decorator(fn):
            @wraps(fn)
            def wrapper(*args, **kwargs):
                session = get_session()
                if not session:
<<<<<<< HEAD
                    raise AuthenticationError(
                        "Authentication required. Please log in."
                    )
                if allowed_roles and session.get("role") not in allowed_roles:
                    raise AuthorizationError(
                        "You do not have permission for this action."
                    )
=======
                    raise AuthenticationError("Authentication required. Please log in.")
                if allowed_roles and session.get("role") not in allowed_roles:
                    raise AuthorizationError("You do not have permission for this action.")
>>>>>>> 9c522c827c2e7bb4f6305f6e7357406792627bc1
                return fn(session, *args, **kwargs)
            return wrapper
        return decorator

    @api.errorhandler(InvalidInputError)
    def handle_invalid_input(error):
        return error_response(str(error), 400)

    @api.errorhandler(AuthenticationError)
    def handle_auth_error(error):
        return error_response(str(error), 401)

    @api.errorhandler(AuthorizationError)
    def handle_authorization_error(error):
        return error_response(str(error), 403)

    @api.errorhandler(StudentNotFoundError)
    def handle_not_found(error):
        return error_response(str(error), 404)
<<<<<<< HEAD
=======

    @api.errorhandler(DuplicateStudentError)
    def handle_duplicate(error):
        return error_response(str(error), 409)

    @api.errorhandler(FileStorageError)
    def handle_file_error(error):
        return error_response(str(error), 500)

    @api.errorhandler(RegistrationError)
    def handle_registration_error(error):
        return error_response(str(error), 400)
>>>>>>> 9c522c827c2e7bb4f6305f6e7357406792627bc1

    @api.errorhandler(DuplicateStudentError)
    def handle_duplicate(error):
        return error_response(str(error), 409)

    @api.errorhandler(FileStorageError)
    def handle_file_error(error):
        return error_response(str(error), 500)

    @api.errorhandler(RegistrationError)
    def handle_registration_error(error):
        return error_response(str(error), 400)

    # LOGIN
    @api.post("/auth/login")
    def login():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return error_response("Request body must be valid JSON.", 400)

        role = str(payload.get("role", "student")).strip().lower()

        if role == "student":
            student_id = (
                payload.get("student_id")
                or payload.get("studentId")
                or payload.get("username")
            )
            password = payload.get("password", "")
            student = service.authenticate_student(student_id, password)
<<<<<<< HEAD

=======
>>>>>>> 9c522c827c2e7bb4f6305f6e7357406792627bc1
            if student is None:
                return error_response("Invalid student ID or password.", 401)

            token = secrets.token_urlsafe(32)
<<<<<<< HEAD
            sessions[token] = {
                "role": "student",
                "student_id": student.student_id,
            }
            student_data = student.to_dict()

=======
            sessions[token] = {"role": "student", "student_id": student.student_id}
            student_data = student.to_dict()
>>>>>>> 9c522c827c2e7bb4f6305f6e7357406792627bc1
            return jsonify({
                "success": True,
                "token": token,
                "role": "student",
                "student": student_data,
                "data": student_data,
            })

        if role in ("registrar", "teacher"):
            expected_key = (role_keys or {}).get(role, "")
            if not expected_key:
                return error_response(
                    f"{role.capitalize()} key is not configured on the server.",
                    503,
                )
<<<<<<< HEAD

            submitted_key = str(payload.get("key", ""))
            if not hmac.compare_digest(submitted_key, expected_key):
                return error_response(f"Invalid {role} key.", 401)
=======
            submitted_key = str(payload.get("key", ""))
            if not hmac.compare_digest(submitted_key, expected_key):
                return error_response(f"Invalid {role} key.", 401)

            token = secrets.token_urlsafe(32)
            sessions[token] = {"role": role}
            return jsonify({
                "success": True,
                "token": token,
                "role": role,
            })

        return error_response("Unsupported role.", 400)
>>>>>>> 9c522c827c2e7bb4f6305f6e7357406792627bc1

            token = secrets.token_urlsafe(32)
            sessions[token] = {"role": role}

            return jsonify({
                "success": True,
                "token": token,
                "role": role,
            })

        return error_response("Unsupported role.", 400)

    # LOGOUT
    @api.post("/auth/logout")
    def logout():
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header.split(" ", 1)[1].strip()
            sessions.pop(token, None)

        return jsonify({"success": True, "message": "Logged out."})

    # STUDENT SELF-REGISTRATION
    @api.post("/students/register")
    def register_student():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return error_response("Request body must be valid JSON.", 400)

        expected_key = (role_keys or {}).get("student", "")
        if not expected_key:
            return error_response(
                "Student registration key is not configured on the server.",
                503,
            )
<<<<<<< HEAD

        submitted_key = str(payload.get("registration_key", ""))
        if not hmac.compare_digest(submitted_key, expected_key):
            return error_response("Invalid student registration key.", 403)

        password = payload.get("password", "")
        student = service.create_student(payload, password)
        student_data = student.to_dict()

=======

        submitted_key = str(payload.get("registration_key", ""))
        if not hmac.compare_digest(submitted_key, expected_key):
            return error_response("Invalid student registration key.", 403)

        password = payload.get("password", "")
        student = service.create_student(payload, password)
        student_data = student.to_dict()
>>>>>>> 9c522c827c2e7bb4f6305f6e7357406792627bc1
        return jsonify({
            "success": True,
            "student": student_data,
            "data": student_data,
        }), 201

<<<<<<< HEAD
    # STUDENT: VIEW OWN INFORMATION
=======
>>>>>>> 9c522c827c2e7bb4f6305f6e7357406792627bc1
    @api.get("/student/me")
    @require_roles("student")
    def get_my_student(session):
        student = service.get_student(session["student_id"])
        student_data = student.to_dict()
<<<<<<< HEAD

=======
>>>>>>> 9c522c827c2e7bb4f6305f6e7357406792627bc1
        return jsonify({
            "success": True,
            "student": student_data,
            "data": student_data,
        })

<<<<<<< HEAD
    # REGISTRAR: LIST ALL STUDENTS
    @api.get("/registrar/students")
    @require_roles("registrar")
    def list_registrar_students(session):
        students = [
            student.to_dict()
            for student in service.list_students()
        ]

        return jsonify({
            "success": True,
            "students": students,
            "data": students,
        })

    # REGISTRAR: CREATE STUDENT
    @api.post("/registrar/students")
    @require_roles("registrar")
    def create_registrar_student(session):
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return error_response("Request body must be valid JSON.", 400)

        password = payload.get("password", "")
        student = service.create_student(payload, password)
        student_data = student.to_dict()

        return jsonify({
            "success": True,
            "student": student_data,
            "data": student_data,
        }), 201

    # REGISTRAR: EDIT STUDENT
    @api.put("/registrar/students/<path:student_id>")
    @require_roles("registrar")
    def update_registrar_student(session, student_id):
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return error_response("Request body must be valid JSON.", 400)

        # Only allow the registrar to edit these fields.
        allowed_fields = ("full_name", "email", "program")
        changes = {
            field: payload[field]
            for field in allowed_fields
            if field in payload
        }

        student = service.update_student(student_id, changes)
        student_data = student.to_dict()

        return jsonify({
            "success": True,
            "student": student_data,
            "data": student_data,
        })

    # REGISTRAR: DELETE STUDENT
    @api.delete("/registrar/students/<path:student_id>")
=======
    @api.get("/registrar/students")
    @require_roles("registrar", "teacher")
    def list_registrar_students(session):
        students = [student.to_dict() for student in service.list_students()]
        return jsonify({
            "success": True,
            "students": students,
            "data": students,
        })

    @api.post("/registrar/students")
    @require_roles("registrar")
    def create_registrar_student(session):
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return error_response("Request body must be valid JSON.", 400)
        password = payload.get("password", "")
        student = service.create_student(payload, password)
        student_data = student.to_dict()
        return jsonify({
            "success": True,
            "student": student_data,
            "data": student_data,
        }), 201

    @api.put("/registrar/students/<student_id>")
    @require_roles("registrar")
    def update_registrar_student(session, student_id):
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return error_response("Request body must be valid JSON.", 400)
        student = service.update_student(student_id, payload)
        student_data = student.to_dict()
        return jsonify({
            "success": True,
            "student": student_data,
            "data": student_data,
        })

    @api.delete("/registrar/students/<student_id>")
>>>>>>> 9c522c827c2e7bb4f6305f6e7357406792627bc1
    @require_roles("registrar")
    def delete_registrar_student(session, student_id):
        service.delete_student(student_id)
        return jsonify({
            "success": True,
            "message": "Student deleted.",
        })

<<<<<<< HEAD
    # TEACHER: FIND STUDENT BY ID
    @api.get("/teacher/students/<path:student_id>")
    @require_roles("teacher")
    def find_teacher_student(session, student_id):
        student = service.get_student(student_id)
        details = student.to_dict()

        # Return only the information needed for CGPA updates.
        student_data = {
            "student_id": student.student_id,
            "full_name": details.get("full_name") or details.get("name", ""),
            "program": details.get("program", ""),
            "cgpa": details.get("cgpa"),
        }
=======
    @api.patch("/teacher/students/<student_id>/cgpa")
    @require_roles("teacher")
    def update_teacher_cgpa(session, student_id):
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return error_response("Request body must be valid JSON.", 400)
        student = service.update_cgpa(student_id, payload.get("cgpa"))
        student_data = student.to_dict()
        return jsonify({
            "success": True,
            "student": student_data,
            "data": student_data,
        })

    @api.post("/teacher/export")
    @require_roles("teacher")
    def export_teacher_students(session):
        path = export_students(service.list_students())
        return jsonify({"success": True, "file": path})

    # Backward-compatible direct routes
    @api.get("/students")
    def list_students():
        students = [student.to_dict() for student in service.list_students()]
        return jsonify({"success": True, "students": students, "data": students})

    @api.post("/students")
    def create_student():
        payload = request.get_json(silent=True) or {}
        student = service.create_student(payload, payload.get("password", ""))
        student_data = student.to_dict()
        return jsonify({"success": True, "student": student_data, "data": student_data}), 201

    @api.get("/students/<student_id>")
    def get_student(student_id):
        student = service.get_student(student_id)
        student_data = student.to_dict()
        return jsonify({"success": True, "student": student_data, "data": student_data})

    @api.put("/students/<student_id>")
    def update_student(student_id):
        payload = request.get_json(silent=True) or {}
        student = service.update_student(student_id, payload)
        student_data = student.to_dict()
        return jsonify({"success": True, "student": student_data, "data": student_data})

    @api.patch("/students/<student_id>/cgpa")
    def update_cgpa(student_id):
        payload = request.get_json(silent=True) or {}
        student = service.update_cgpa(student_id, payload.get("cgpa"))
        student_data = student.to_dict()
        return jsonify({"success": True, "student": student_data, "data": student_data})

    @api.delete("/students/<student_id>")
    def delete_student(student_id):
        service.delete_student(student_id)
        return jsonify({"success": True, "message": "Student deleted."})

    @api.post("/students/export")
    def export():
        path = export_students(service.list_students())
        return jsonify({"success": True, "file": path})
>>>>>>> 9c522c827c2e7bb4f6305f6e7357406792627bc1

        return jsonify({
            "success": True,
            "student": student_data,
            "data": student_data,
        })

    # TEACHER: UPDATE CGPA ONLY
    @api.patch("/teacher/students/<path:student_id>/cgpa")
    @require_roles("teacher")
    def update_teacher_cgpa(session, student_id):
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return error_response("Request body must be valid JSON.", 400)

        student = service.update_cgpa(student_id, payload.get("cgpa"))
        student_data = student.to_dict()

        return jsonify({
            "success": True,
            "student": student_data,
            "data": student_data,
        })

    # TEACHER: EXPORT STUDENT RECORDS
    @api.post("/teacher/export")
    @require_roles("teacher")
    def export_teacher_students(session):
        path = export_students(service.list_students())
        return jsonify({"success": True, "file": path})

    # Backward-compatible routes, restricted to authorized roles.
    @api.get("/students")
    @require_roles("registrar")
    def list_students(session):
        return list_registrar_students.__wrapped__(session)

    @api.post("/students")
    @require_roles("registrar")
    def create_student(session):
        return create_registrar_student.__wrapped__(session)

    @api.get("/students/<path:student_id>")
    @require_roles("registrar")
    def get_student(session, student_id):
        student = service.get_student(student_id)
        student_data = student.to_dict()
        return jsonify({
            "success": True,
            "student": student_data,
            "data": student_data,
        })

    @api.put("/students/<path:student_id>")
    @require_roles("registrar")
    def update_student(session, student_id):
        return update_registrar_student.__wrapped__(session, student_id)

    @api.patch("/students/<path:student_id>/cgpa")
    @require_roles("teacher")
    def update_cgpa(session, student_id):
        return update_teacher_cgpa.__wrapped__(session, student_id)

    @api.delete("/students/<path:student_id>")
    @require_roles("registrar")
    def delete_student(session, student_id):
        return delete_registrar_student.__wrapped__(session, student_id)

    @api.post("/students/export")
    @require_roles("teacher")
    def export(session):
        return export_teacher_students.__wrapped__(session)

    return api