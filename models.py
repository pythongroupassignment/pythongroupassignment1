from dataclasses import dataclass


@dataclass
class Student:
    student_id: str
    name: str
    email: str
    program: str

    def __str__(self):
        return (
            f"ID: {self.student_id} | Name: {self.name} | "
            f"Email: {self.email} | Program: {self.program}"
        )
