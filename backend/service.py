from werkzeug.security import generate_password_hash, check_password_hash
from exceptions import DuplicateStudentError, StudentNotFoundError
from models import Student
from validation import StudentValidator


class StudentService:
    def __init__(self, database):
        self.db = database

    @staticmethod
    def _row_to_student(row):
        if row is None:
            return None
        return Student.from_row(row)

    def create_student(self, data, password):
        student_id = StudentValidator.validate_student_id(
            data.get("student_id")
        )

        name = StudentValidator.validate_name(
            data.get("full_name") or data.get("name")
        )

        email = StudentValidator.validate_email(data.get("email"))
        program = StudentValidator.validate_program(data.get("program"))
        cgpa = StudentValidator.validate_cgpa(data.get("cgpa", 0))
        password = StudentValidator.validate_password(password)
        password_hash = generate_password_hash(password)

        try:
            self.db.execute(
                """INSERT INTO students
                (student_id, name, email, program, cgpa, password_hash)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (student_id, name, email, program, cgpa, password_hash),
            )
        except Exception as error:
            message = str(error).lower()
            if "unique" in message or "primary key" in message:
                raise DuplicateStudentError(
                    "That student ID or email is already registered."
                ) from error
            raise

        return self.get_student(student_id)

    def get_student(self, student_id):
        student_id = StudentValidator.validate_student_id(student_id)

        row = self.db.fetch_one(
            "SELECT * FROM students WHERE student_id = ?",
            (student_id,),
        )

        student = self._row_to_student(row)

        if student is None:
            raise StudentNotFoundError("Student was not found.")

        return student

    def list_students(self):
        rows = self.db.fetch_all(
            "SELECT * FROM students ORDER BY name COLLATE NOCASE"
        )
        return [self._row_to_student(row) for row in rows]

    def update_student(self, student_id, data):
        current = self.get_student(student_id)

        name = StudentValidator.validate_name(
            data.get("full_name") or data.get("name") or current.name
        )

        email = StudentValidator.validate_email(
            data.get("email", current.email)
        )
        program = StudentValidator.validate_program(
            data.get("program", current.program)
        )

        try:
            self.db.execute(
                """UPDATE students SET name=?, email=?, program=?
                WHERE student_id=?""",
                (name, email, program, current.student_id),
            )
        except Exception as error:
            if "unique" in str(error).lower():
                raise DuplicateStudentError(
                    "That email is already in use."
                ) from error
            raise

        return self.get_student(student_id)

    def update_cgpa(self, student_id, cgpa):
        self.get_student(student_id)
        value = StudentValidator.validate_cgpa(cgpa)

        self.db.execute(
            "UPDATE students SET cgpa=? WHERE student_id=?",
            (value, student_id),
        )
        return self.get_student(student_id)

    def delete_student(self, student_id):
        self.get_student(student_id)
        self.db.execute(
            "DELETE FROM students WHERE student_id=?",
            (student_id,),
        )

    def authenticate_student(self, student_id, password):
        student = self.get_student(student_id)

        if not student.password_hash:
            return None

        if not check_password_hash(
            student.password_hash, str(password or "")
        ):
            return None

        return student