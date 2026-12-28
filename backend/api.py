"""HTTP API routes for the Student Registration System (standard library only)."""
import hmac
import json
import re
import secrets
import threading
from urllib.parse import unquote, urlsplit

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

MAX_BODY_BYTES = 1024 * 1024


class StudentAPI:
    def __init__(self, service, role_keys=None, export_path=None):
        self.service = service
        self.role_keys = role_keys or {}
        self.export_path = export_path
        self.sessions = {}
        self._sessions_lock = threading.Lock()

    @staticmethod
    def _error(message, status):
        return {"success": False, "error": str(message), "message": str(message)}, status

    @staticmethod
    def _ok(data, status=200):
        return data, status

    def _session(self, headers):
        auth = headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return None
        token = auth.split(" ", 1)[1].strip()
        with self._sessions_lock:
            return self.sessions.get(token)

    def _require(self, headers, *roles):
        session = self._session(headers)
        if not session:
            raise AuthenticationError("Authentication required. Please log in.")
        if roles and session.get("role") not in roles:
            raise AuthorizationError("You do not have permission for this action.")
        return session

    @staticmethod
    def _student_payload(student):
        data = student.to_dict()
        return {"success": True, "student": data, "data": data}

    @staticmethod
    def _json_object(body):
        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
        return payload if isinstance(payload, dict) else None

    def dispatch(self, method, raw_path, headers, body):
        path = urlsplit(raw_path).path
        if path == "/":
            return self._ok({"success": True, "message": "Student Registration System API is running."})
        if not path.startswith("/api/"):
            return self._error("Not found.", 404)
        route = path[4:]
        payload = self._json_object(body) if body else None

        try:
            # Authentication
            if route == "/auth/login" and method == "POST":
                if payload is None:
                    return self._error("Request body must be valid JSON.", 400)
                role = str(payload.get("role", "student")).strip().lower()
                if role == "student":
                    student_id = payload.get("student_id") or payload.get("studentId") or payload.get("username")
                    try:
                        student = self.service.authenticate_student(student_id, payload.get("password", ""))
                    except StudentNotFoundError:
                        student = None
                    if student is None:
                        return self._error("Invalid student ID or password.", 401)
                    token = secrets.token_urlsafe(32)
                    with self._sessions_lock:
                        self.sessions[token] = {"role": "student", "student_id": student.student_id}
                    data = student.to_dict()
                    return self._ok({"success": True, "token": token, "role": "student", "student": data, "data": data})
                if role in ("registrar", "teacher"):
                    expected = self.role_keys.get(role, "")
                    if not expected:
                        return self._error(f"{role.capitalize()} key is not configured on the server.", 503)
                    if not hmac.compare_digest(str(payload.get("key", "")), str(expected)):
                        return self._error(f"Invalid {role} key.", 401)
                    token = secrets.token_urlsafe(32)
                    with self._sessions_lock:
                        self.sessions[token] = {"role": role}
                    return self._ok({"success": True, "token": token, "role": role})
                return self._error("Unsupported role.", 400)

            if route == "/auth/logout" and method == "POST":
                auth = headers.get("Authorization", "")
                if auth.startswith("Bearer "):
                    with self._sessions_lock:
                        self.sessions.pop(auth.split(" ", 1)[1].strip(), None)
                return self._ok({"success": True, "message": "Logged out."})

            if route == "/students/register" and method == "POST":
                if payload is None:
                    return self._error("Request body must be valid JSON.", 400)
                expected = self.role_keys.get("student", "")
                if not expected:
                    return self._error("Student registration key is not configured on the server.", 503)
                if not hmac.compare_digest(str(payload.get("registration_key", "")), str(expected)):
                    return self._error("Invalid student registration key.", 403)
                student = self.service.create_student(payload, payload.get("password", ""))
                return self._ok(self._student_payload(student), 201)

            if route == "/student/me" and method == "GET":
                session = self._require(headers, "student")
                return self._ok(self._student_payload(self.service.get_student(session["student_id"])))

            if route == "/registrar/students":
                if method == "GET":
                    self._require(headers, "registrar")
                    students = [s.to_dict() for s in self.service.list_students()]
                    return self._ok({"success": True, "students": students, "data": students})
                if method == "POST":
                    self._require(headers, "registrar")
                    if payload is None:
                        return self._error("Request body must be valid JSON.", 400)
                    student = self.service.create_student(payload, payload.get("password", ""))
                    return self._ok(self._student_payload(student), 201)

            # Capture encoded student IDs as one segment, then decode. This supports IDs containing '/'.
            m = re.fullmatch(r"/(registrar|teacher)/students/(.+?)(/cgpa)?", route)
            if m:
                area, encoded_id, suffix = m.groups()
                student_id = unquote(encoded_id)
                if area == "registrar" and suffix is None:
                    if method == "PUT":
                        self._require(headers, "registrar")
                        if payload is None:
                            return self._error("Request body must be valid JSON.", 400)
                        allowed = ("full_name", "name", "email", "program")
                        changes = {k: payload[k] for k in allowed if k in payload}
                        return self._ok(self._student_payload(self.service.update_student(student_id, changes)))
                    if method == "DELETE":
                        self._require(headers, "registrar")
                        self.service.delete_student(student_id)
                        return self._ok({"success": True, "message": "Student deleted."})
                if area == "teacher":
                    if suffix is None and method == "GET":
                        self._require(headers, "teacher")
                        student = self.service.get_student(student_id)
                        full = student.to_dict()
                        details = {"student_id": student.student_id, "full_name": full.get("full_name", student.name), "program": student.program, "cgpa": full.get("cgpa")}
                        return self._ok({"success": True, "student": details, "data": details})
                    if suffix == "/cgpa" and method == "PATCH":
                        self._require(headers, "teacher")
                        if payload is None:
                            return self._error("Request body must be valid JSON.", 400)
                        return self._ok(self._student_payload(self.service.update_cgpa(student_id, payload.get("cgpa"))))

            if route == "/teacher/export" and method == "POST":
                self._require(headers, "teacher")
                path = export_students(self.service.list_students(), self.export_path)
                return self._ok({"success": True, "file": path})

            # Compatibility endpoints from the previous API; keep them role-protected.
            if route == "/students" and method == "GET":
                self._require(headers, "registrar")
                students = [s.to_dict() for s in self.service.list_students()]
                return self._ok({"success": True, "students": students, "data": students})
            if route == "/students" and method == "POST":
                self._require(headers, "registrar")
                if payload is None:
                    return self._error("Request body must be valid JSON.", 400)
                return self._ok(self._student_payload(self.service.create_student(payload, payload.get("password", ""))), 201)
            m = re.fullmatch(r"/students/(.+?)(/cgpa)?", route)
            if m:
                encoded_id, suffix = m.groups()
                student_id = unquote(encoded_id)
                if suffix == "/cgpa" and method == "PATCH":
                    self._require(headers, "teacher")
                    if payload is None:
                        return self._error("Request body must be valid JSON.", 400)
                    return self._ok(self._student_payload(self.service.update_cgpa(student_id, payload.get("cgpa"))))
                if suffix is None and method == "GET":
                    self._require(headers, "registrar")
                    return self._ok(self._student_payload(self.service.get_student(student_id)))
                if suffix is None and method == "PUT":
                    self._require(headers, "registrar")
                    if payload is None:
                        return self._error("Request body must be valid JSON.", 400)
                    return self._ok(self._student_payload(self.service.update_student(student_id, payload)))
                if suffix is None and method == "DELETE":
                    self._require(headers, "registrar")
                    self.service.delete_student(student_id)
                    return self._ok({"success": True, "message": "Student deleted."})
            if route == "/students/export" and method == "POST":
                self._require(headers, "teacher")
                path = export_students(self.service.list_students(), self.export_path)
                return self._ok({"success": True, "file": path})

            return self._error("Not found.", 404)
        except InvalidInputError as error:
            return self._error(error, 400)
        except AuthenticationError as error:
            return self._error(error, 401)
        except AuthorizationError as error:
            return self._error(error, 403)
        except StudentNotFoundError as error:
            return self._error(error, 404)
        except DuplicateStudentError as error:
            return self._error(error, 409)
        except FileStorageError as error:
            return self._error(error, 500)
        except RegistrationError as error:
            return self._error(error, 400)
        except Exception:
            # Avoid exposing SQL errors, file paths, or internal details to clients.
            return self._error("An unexpected server error occurred.", 500)
