import sqlite3
from exceptions import DuplicateStudentError, StudentNotFoundError
from validation import validate_student

class StudentService:
    def __init__(self, database):
        self.db = database

    def register(self, student):
        validate_student(student)
        try:
            self.db.execute("INSERT INTO students VALUES (?, ?, ?, ?)",
                            student.to_tuple())
        except sqlite3.IntegrityError as error:
            raise DuplicateStudentError("Student ID already exists.") from error

    def list_students(self):
        return self.db.execute("SELECT * FROM students ORDER BY student_id")

    def search(self, student_id):
        rows = self.db.execute("SELECT * FROM students WHERE student_id = ?",
                               (student_id,))
        if not rows:
            raise StudentNotFoundError("Student not found.")
        return rows

    def delete(self, student_id):
        self.search(student_id)
        self.db.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
