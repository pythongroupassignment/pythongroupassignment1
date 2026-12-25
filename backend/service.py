import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from models import Student
from exceptions import (
    DuplicateStudentError, StudentNotFoundError, InvalidInputError,
    AuthenticationError
)
from validation import validate_student_data, validate_cgpa


class StudentService:
    def __init__(self, database):
        self.db = database

    def create_student(self, data, password):
        values = validate_student_data(data)
        if not password or len(str(password)) < 6:
            raise InvalidInputError("Password must contain at least 6 characters.")
        password_hash = generate_password_hash(str(password))
        try:
            self.db.execute(
                """INSERT INTO students
                   (student_id, name, email, program, password_hash, cgpa)
                   VALUES (?, ?, ?, ?, ?, 0.0)""",
                (*values, password_hash)
            )
        except sqlite3.IntegrityError as error:
            raise DuplicateStudentError("Student ID already exists.") from error
        return self.get_student(values[0])

    def register(self, student):
        # Compatibility helper for the original Student model.
        return self.create_student({
            "student_id": student.student_id,
            "name": student.name,
            "email": student.email,
            "program": student.program,
        }, "ChangeMe123!")

    def authenticate_student(self, student_id, password):
        if not student_id or not password:
            return None
        rows = self.db.execute(
            "SELECT * FROM students WHERE student_id = ?", (str(student_id).strip(),)
        )
        if not rows or not rows[0]["password_hash"]:
            return None
        if not check_password_hash(rows[0]["password_hash"], str(password)):
            return None
        return Student.from_row(rows[0])

    def list_students(self):
        rows = self.db.execute(
            "SELECT * FROM students ORDER BY student_id"
        )
        return [Student.from_row(row) for row in rows]

    def get_student(self, student_id):
        rows = self.db.execute(
            "SELECT * FROM students WHERE student_id = ?", (str(student_id).strip(),)
        )
        if not rows:
            raise StudentNotFoundError("Student not found.")
        return Student.from_row(rows[0])

    def search(self, student_id):
        student = self.get_student(student_id)
        return [student.to_tuple()]

    def update_student(self, student_id, data):
        current = self.get_student(student_id)
        name = str(data.get("name", current.name)).strip()
        email = str(data.get("email", current.email)).strip()
        program = str(data.get("program", current.program)).strip()
        validate_student_data({
            "student_id": student_id, "name": name,
            "email": email, "program": program
        })
        self.db.execute(
            "UPDATE students SET name=?, email=?, program=? WHERE student_id=?",
            (name, email, program, student_id)
        )
        if data.get("password"):
            password = str(data["password"])
            if len(password) < 6:
                raise InvalidInputError("Password must contain at least 6 characters.")
            self.db.execute(
                "UPDATE students SET password_hash=? WHERE student_id=?",
                (generate_password_hash(password), student_id)
            )
        return self.get_student(student_id)

    def update_cgpa(self, student_id, cgpa):
        self.get_student(student_id)
        value = validate_cgpa(cgpa)
        self.db.execute(
            "UPDATE students SET cgpa=? WHERE student_id=?", (value, student_id)
        )
        return self.get_student(student_id)

    def delete_student(self, student_id):
        self.get_student(student_id)
        self.db.execute("DELETE FROM students WHERE student_id=?", (student_id,))

    def delete(self, student_id):
        self.delete_student(student_id)
