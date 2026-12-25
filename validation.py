<<<<<<< HEAD
import re
from exceptions import InvalidInputError


class StudentValidator:
    @staticmethod
    def validate_student_id(student_id):
        value = str(student_id or "").strip()
        if not value or len(value) > 40:
            raise InvalidInputError("Enter a valid student ID.")
        return value

    @staticmethod
    def validate_full_name(full_name):
        value = " ".join(str(full_name or "").split())
        if len(value) < 2 or len(value) > 100:
            raise InvalidInputError("Full name must contain 2 to 100 characters.")
        return value

    @staticmethod
    def validate_email(email):
        value = str(email or "").strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise InvalidInputError("Enter a valid email address.")
        return value

    @staticmethod
    def validate_program(program):
        value = str(program or "").strip()
        if not value or len(value) > 100:
            raise InvalidInputError("Enter a valid program.")
        return value

    @staticmethod
    def validate_cgpa(cgpa):
        try:
            value = float(cgpa)
        except (TypeError, ValueError):
            raise InvalidInputError("CGPA must be a number from 0.00 to 4.00.")
        if not 0.0 <= value <= 4.0:
            raise InvalidInputError("CGPA must be between 0.00 and 4.00.")
        return round(value, 2)

    @staticmethod
    def validate_password(password):
        value = str(password or "")
        if len(value) < 8:
            raise InvalidInputError("Password must contain at least 8 characters.")
        return value
=======
from exceptions import InvalidInputError

def validate_student(student):
    if not all(student.to_tuple()):
        raise InvalidInputError("All fields are required.")
    if "@" not in student.email:
        raise InvalidInputError("Enter a valid email address.")
>>>>>>> origin/main
