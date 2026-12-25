import sqlite3
from pathlib import Path
from contextlib import closing


class Database:
    """Small SQLite data-access layer with automatic schema upgrades."""

    def __init__(self, path="students.db"):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self):
        connection = sqlite3.connect(self.path, timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self):
        with closing(self.connect()) as connection:
            with connection:
                connection.execute("""
                    CREATE TABLE IF NOT EXISTS students (
                        student_id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        email TEXT NOT NULL UNIQUE,
                        program TEXT NOT NULL,
                        password_hash TEXT,
                        cgpa REAL NOT NULL DEFAULT 0.0
                    )
                """)
                existing = {
                    row["name"] for row in
                    connection.execute("PRAGMA table_info(students)").fetchall()
                }
                if "password_hash" not in existing:
                    connection.execute("ALTER TABLE students ADD COLUMN password_hash TEXT")
                if "cgpa" not in existing:
                    connection.execute(
                        "ALTER TABLE students ADD COLUMN cgpa REAL NOT NULL DEFAULT 0.0"
                    )

    def execute(self, sql, parameters=()):
        with closing(self.connect()) as connection:
            with connection:
                cursor = connection.execute(sql, parameters)
                if sql.lstrip().upper().startswith(("SELECT", "PRAGMA")):
                    return cursor.fetchall()
                return cursor.rowcount

    def fetch_one(self, sql, parameters=()):
        with closing(self.connect()) as connection:
            cursor = connection.execute(sql, parameters)
            return cursor.fetchone()

    def fetch_all(self, sql, parameters=()):
        with closing(self.connect()) as connection:
            cursor = connection.execute(sql, parameters)
            return cursor.fetchall()
