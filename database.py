import sqlite3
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
