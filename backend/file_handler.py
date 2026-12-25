import os
from pathlib import Path
from exceptions import FileStorageError


def export_students(rows, filename=None):
    """Export all supplied student records as a UTF-8 text file."""
    filename = filename or os.environ.get("EXPORT_FILE", "exports/students_export.txt")
    path = Path(filename)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as file:
            file.write("Student ID | Name | Email | Program | CGPA\n")
            for student in rows:
                file.write(
                    f"{student.student_id} | {student.name} | "
                    f"{student.email} | {student.program} | {student.cgpa:.2f}\n"
                )
        return str(path)
    except OSError as error:
        raise FileStorageError("Could not export student records.") from error
