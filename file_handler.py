<<<<<<< HEAD
import csv
from pathlib import Path
from exceptions import FileStorageError


def export_students(rows, filename="student_export.txt"):
    """Export student rows to a readable UTF-8 text file."""
    path = Path(filename)
    try:
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, delimiter="|")
            writer.writerow(["Student ID", "Full name", "Email", "Program", "CGPA"])
            for student in rows:
                writer.writerow([
                    student.student_id,
                    student.full_name,
                    student.email,
                    student.program,
                    f"{student.cgpa:.2f}",
                ])
        return str(path.resolve())
    except (OSError, csv.Error) as error:
        raise FileStorageError(f"Could not export student records: {error}") from error
=======
from pathlib import Path
from exceptions import FileStorageError

def export_students(rows, filename):
    try:
        with Path(filename).open("w", encoding="utf-8") as file:
            for row in rows:
                file.write(" | ".join(row) + "\n")
    except OSError as error:
        raise FileStorageError("Could not export file.") from error
>>>>>>> origin/main
