
import sqlite3
from pathlib import Path
from contextlib import contextmanager

# Database file will be created beside this Python file
DB_PATH = Path(__file__).resolve().parent / "students.db"


@contextmanager
def get_connection():
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                program TEXT NOT NULL
            )
        """)


if __name__ == "__main__":
    initialize_database()
    print("Database created successfully!")
    print(f"Location: {DB_PATH}")
