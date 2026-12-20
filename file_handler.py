"""Read and write a list of dictionaries in a text file."""
import ast
from threading import RLock
from pathlib import Path

DATA_FILE = Path(__file__).with_name("students.txt")
_lock = RLock()
FIELDS = ("student_id", "name", "email", "program")


def load_student_records():
    with _lock:
        if not DATA_FILE.exists():
            return []
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            text = file.read().strip()
        if not text:
            return []
        records = ast.literal_eval(text)
        if not isinstance(records, list):
            raise ValueError("Student file must contain a list.")
        for record in records:
            if not isinstance(record, dict) or not all(
                field in record and isinstance(record[field], str)
                for field in FIELDS
            ):
                raise ValueError("Invalid student record in file.")
        return records


def save_student_records(records):
    with _lock:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            file.write(repr(records))
