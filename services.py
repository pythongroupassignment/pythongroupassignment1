"""Business logic connecting GUI, validation, models, and file storage."""
import csv
from threading import RLock

from models import Student
from validation import validate_student
from file_handler import load_student_records, save_student_records
from exceptions import DuplicateStudentError, StudentNotFoundError


class StudentRegistry:
    def __init__(self):
        self._lock = RLock()

    def register_student(self, student_id, name, email, program):
        values = validate_student(student_id, name, email, program)
        student = Student(*values)

        with self._lock:
            records = load_student_records()
            if any(row["student_id"] == student.student_id for row in records):
                raise DuplicateStudentError(
                    f"Student ID {student.student_id} already exists."
                )
            records.append(student.to_dict())
            save_student_records(records)
        return student

    def find_student(self, student_id):
        student_id = student_id.strip()
        with self._lock:
            for record in load_student_records():
                if record["student_id"] == student_id:
                    return Student.from_dict(record)
        raise StudentNotFoundError(f"Student {student_id} was not found.")

    def list_students(self):
        with self._lock:
            records = load_student_records()
        students = [Student.from_dict(record) for record in records]
        return sorted(students, key=lambda student: student.student_id)

    def remove_student(self, student_id):
        student_id = student_id.strip()
        with self._lock:
            records = load_student_records()
            for index, record in enumerate(records):
                if record["student_id"] == student_id:
                    removed = Student.from_dict(records.pop(index))
                    save_student_records(records)
                    return removed
        raise StudentNotFoundError(f"Student {student_id} was not found.")

    def export_students(self, destination):
        students = self.list_students()
        fields = ["student_id", "name", "email", "program"]
        with open(destination, "w", newline="", encoding="utf-8-sig") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(student.to_dict() for student in students)
        return f"Exported {len(students)} student(s)."

    def import_students(self, source):
        imported = 0
        skipped = 0
        errors = []
        with open(source, "r", newline="", encoding="utf-8-sig") as csv_file:
            reader = csv.DictReader(csv_file)
            required = {"student_id", "name", "email", "program"}
            if not reader.fieldnames or not required.issubset(reader.fieldnames):
                raise ValueError(
                    "CSV must contain: student_id, name, email, program."
                )
            for line_number, row in enumerate(reader, start=2):
                try:
                    values = validate_student(
                        row.get("student_id", ""), row.get("name", ""),
                        row.get("email", ""), row.get("program", "")
                    )
                    student = Student(*values)
                    with self._lock:
                        records = load_student_records()
                        if any(r["student_id"] == student.student_id for r in records):
                            skipped += 1
                            continue
                        records.append(student.to_dict())
                        save_student_records(records)
                    imported += 1
                except Exception as error:
                    skipped += 1
                    errors.append(f"Line {line_number}: {error}")
        return {"imported": imported, "skipped": skipped, "errors": errors}
