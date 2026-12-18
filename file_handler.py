"""
File-based persistence using Python dictionary/list notation.

The students.txt file is a Python literal, not JSON.
Only ast.literal_eval() is used to parse stored data.
"""
import ast
import os
import pprint
import tempfile
from pathlib import Path
from threading import RLock

from exceptions import FileStorageError

DATA_FILE = Path(__file__).with_name("students.txt")
_LOCK = RLock()


def load_student_records():
    """Load and return a list of student dictionaries."""
    with _LOCK:
        if not DATA_FILE.exists():
            return []
        try:
            raw = DATA_FILE.read_text(encoding="utf-8").strip()
            if not raw:
                return []
            records = ast.literal_eval(raw)
            if not isinstance(records, list) or not all(
                isinstance(record, dict) for record in records
            ):
                raise ValueError("Expected a list of student dictionaries.")
            required = {"student_id", "name", "email", "program"}
            for record in records:
                if not required.issubset(record):
                    raise ValueError("A student record is missing required fields.")
            return records
        except (OSError, SyntaxError, ValueError, TypeError) as error:
            raise FileStorageError(
                f"Could not read {DATA_FILE.name}: {error}"
            ) from error


def save_student_records(records):
    """Atomically save a list of student dictionaries."""
    if not isinstance(records, list) or not all(
        isinstance(record, dict) for record in records
    ):
        raise TypeError("records must be a list of dictionaries")

    temporary_path = None
    with _LOCK:
        try:
            DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=DATA_FILE.parent,
                delete=False, suffix=".tmp"
            ) as temp:
                pprint.pprint(records, stream=temp, sort_dicts=False)
                temporary_path = Path(temp.name)
            os.replace(temporary_path, DATA_FILE)
        except OSError as error:
            if temporary_path and temporary_path.exists():
                temporary_path.unlink(missing_ok=True)
            raise FileStorageError(
                f"Could not save {DATA_FILE.name}: {error}"
            ) from error
