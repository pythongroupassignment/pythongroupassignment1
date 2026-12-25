import sqlite3
<<<<<<< HEAD
from pathlib import Path
from threading import RLock


class Database:
    def __init__(self, database_name="students.db"):
        self.database_path = Path(database_name).resolve()
        self.lock = RLock()
        self.initialize()

    def connect(self):
        connection = sqlite3.connect(self.database_path, timeout=30)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self):
        with self.lock, self.connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    student_id TEXT PRIMARY KEY,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    program TEXT NOT NULL,
                    cgpa REAL NOT NULL CHECK(cgpa >= 0 AND cgpa <= 4),
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            connection.commit()

    def execute(self, query, parameters=()):
        with self.lock, self.connect() as connection:
            cursor = connection.execute(query, parameters)
            connection.commit()
            return cursor

    def fetch_one(self, query, parameters=()):
        with self.lock, self.connect() as connection:
            return connection.execute(query, parameters).fetchone()

    def fetch_all(self, query, parameters=()):
        with self.lock, self.connect() as connection:
            return connection.execute(query, parameters).fetchall()
=======
from contextlib import closing

class Database:
    def __init__(self, path="students.db"):
        self.path = path
        with closing(self.connect()) as connection:
            with connection:
                connection.execute("""
                    CREATE TABLE IF NOT EXISTS students (
                        student_id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        email TEXT NOT NULL,
                        program TEXT NOT NULL
                    )
                """)

    def connect(self):
        return sqlite3.connect(self.path)

    def execute(self, sql, parameters=()):
        with closing(self.connect()) as connection:
            with connection:
                cursor = connection.execute(sql, parameters)
                return cursor.fetchall()
>>>>>>> origin/main
