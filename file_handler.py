from pathlib import Path
from exceptions import FileStorageError

def export_students(rows, filename):
    try:
        with Path(filename).open("w", encoding="utf-8") as file:
            for row in rows:
                file.write(" | ".join(row) + "\n")
    except OSError as error:
        raise FileStorageError("Could not export file.") from error
