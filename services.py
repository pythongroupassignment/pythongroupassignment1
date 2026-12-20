"""Functions that manage student records."""
import csv
from threading import RLock
from models import create_student, student_to_string
from validation import validate_student
from file_handler import load_student_records, save_student_records, FIELDS

_lock = RLock()


def register_student(student_id, name, email, program):
    values = validate_student(student_id, name, email, program)
    student = create_student(*values)
    with _lock:
        records = load_student_records()
        for record in records:
            if record["student_id"] == student["student_id"]:
                raise ValueError("Student ID already exists.")
        records.append(student)
        save_student_records(records)
    return student


def find_student(student_id):
    student_id = student_id.strip()
    with _lock:
        for record in load_student_records():
            if record["student_id"] == student_id:
                return record
    raise LookupError("Student not found.")


def list_students():
    with _lock:
        records = load_student_records()
    return sorted(records, key=lambda record: record["student_id"])


def remove_student(student_id):
    student_id = student_id.strip()
    with _lock:
        records = load_student_records()
        for index, record in enumerate(records):
            if record["student_id"] == student_id:
                removed = records.pop(index)
                save_student_records(records)
                return removed
    raise LookupError("Student not found.")


def export_students(destination):
    students = list_students()
    with open(destination, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(students)
    return f"Exported {len(students)} student(s)."


def import_students(source):
    imported = 0
    skipped = 0
    errors = []
    with open(source, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames):
            raise ValueError("CSV must contain student_id, name, email, program.")
        for line_number, row in enumerate(reader, start=2):
            try:
                register_student(*(row.get(field) or "" for field in FIELDS))
                imported += 1
            except ValueError as error:
                skipped += 1
                errors.append(f"Line {line_number}: {error}")
    return {"imported": imported, "skipped": skipped, "errors": errors}
