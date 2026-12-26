from dataclasses import dataclass


@dataclass
class Student:
    student_id: str
    name: str
    email: str
    program: str
    cgpa: float = 0.0
    password_hash: str | None = None

    def to_tuple(self):
        return (
            self.student_id,
            self.name,
            self.email,
            self.program,
            self.cgpa,
        )

    def to_dict(self):
        return {
            "student_id": self.student_id,
            "full_name": self.name,
            "name": self.name,
            "email": self.email,
            "program": self.program,
            "cgpa": float(self.cgpa),
        }

    @classmethod
    def from_row(cls, row):
        return cls(
            student_id=row["student_id"],
            name=row["name"],
            email=row["email"],
            program=row["program"],
            cgpa=float(row["cgpa"]) if row["cgpa"] is not None else 0.0,
            password_hash=(
                row["password_hash"]
                if "password_hash" in row.keys()
                else None
            ),
        )