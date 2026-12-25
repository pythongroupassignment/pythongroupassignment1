<<<<<<< HEAD
from dataclasses import dataclass


@dataclass
class Student:
    student_id: str
    full_name: str
    email: str
    program: str
    cgpa: float
    password_hash: str = ""

    def to_dict(self, include_password_hash=False):
        result = {
            "student_id": self.student_id,
            "full_name": self.full_name,
            "email": self.email,
            "program": self.program,
            "cgpa": self.cgpa,
        }
        if include_password_hash:
            result["password_hash"] = self.password_hash
        return result
=======
class Student:
    def __init__(self, student_id, name, email, program):
        self.student_id = student_id.strip()
        self.name = name.strip()
        self.email = email.strip()
        self.program = program.strip()

    def to_tuple(self):
        return (self.student_id, self.name, self.email, self.program)
>>>>>>> origin/main
