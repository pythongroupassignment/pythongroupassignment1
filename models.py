"""Student data model used throughout the application."""
from dataclasses import dataclass, asdict


@dataclass
class Student:
    student_id: str
    name: str
    email: str
    program: str

    def to_dict(self):
        """Convert this Student object to a dictionary for file storage."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        """Create a Student object from a stored dictionary."""
        return cls(
            student_id=data["student_id"],
            name=data["name"],
            email=data["email"],
            program=data["program"],
        )

    def __str__(self):
        return (
            f"ID: {self.student_id} | Name: {self.name} | "
            f"Email: {self.email} | Program: {self.program}"
        )
