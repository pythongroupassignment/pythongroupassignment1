
import threading

from database import get_connection, initialize_database
from models import Student
from validation import validate_student
from exceptions import (
    DuplicateStudentError,
    StudentNotFoundError
)


class StudentRegistry:

    def __init__(self):
        self._lock = threading.RLock()
        initialize_database()

    def register_student(self, student_id, name, email, program):

        values = validate_student(
            student_id, name, email, program
        )

        student_id, name, email, program = values

        with self._lock:
            try:
                with get_connection() as connection:
                    connection.execute("""
                        INSERT INTO students
                        (student_id, name, email, program)
                        VALUES (?, ?, ?, ?)
                    """, (student_id, name, email, program))

            except Exception as error:
                import sqlite3
                if isinstance(error, sqlite3.IntegrityError):
                    raise DuplicateStudentError(
                        f"Student ID {student_id} already exists."
                    )
                raise

        return Student(student_id, name, email, program)

    def find_student(self, student_id):

        with self._lock:
            with get_connection() as connection:
                result = connection.execute("""
                    SELECT * FROM students
                    WHERE student_id = ?
                """, (student_id.strip(),)).fetchone()

        if result is None:
            raise StudentNotFoundError(
                f"Student {student_id} was not found."
            )

        return Student(
            result["student_id"],
            result["name"],
            result["email"],
            result["program"]
        )

    def list_students(self):

        with self._lock:
            with get_connection() as connection:
                results = connection.execute("""
                    SELECT * FROM students
                    ORDER BY student_id
                """).fetchall()

        return [
            Student(
                row["student_id"],
                row["name"],
                row["email"],
                row["program"]
            )
            for row in results
        ]

    def remove_student(self, student_id):

        student_id = student_id.strip()

        with self._lock:
            with get_connection() as connection:
                result = connection.execute("""
                    SELECT * FROM students
                    WHERE student_id = ?
                """, (student_id,)).fetchone()

                if result is None:
                    raise StudentNotFoundError(
                        f"Student {student_id} was not found."
                    )

                connection.execute("""
                    DELETE FROM students
                    WHERE student_id = ?
                """, (student_id,))

        return Student(
            result["student_id"],
            result["name"],
            result["email"],
            result["program"]
        )
