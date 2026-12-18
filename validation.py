"""Validation rules for student registration."""
import re
from exceptions import InvalidInputError


def validate_student(student_id, name, email, program):
    """Validate and normalize student fields; return a tuple of strings."""
    values = (student_id, name, email, program)

    if not all(isinstance(value, str) for value in values):
        raise InvalidInputError("All student fields must be text.")

    student_id = student_id.strip()
    name = name.strip()
    email = email.strip()
    program = program.strip()

    if not all((student_id, name, email, program)):
        raise InvalidInputError("All fields are required.")

    if not re.fullmatch(r"[A-Za-z0-9_-]{2,20}", student_id):
        raise InvalidInputError(
            "Student ID must be 2-20 characters and contain only "
            "letters, numbers, underscores, or hyphens."
        )

    if len(name) < 2:
        raise InvalidInputError("Name must contain at least 2 characters.")

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise InvalidInputError("Please enter a valid email address.")

    if len(program) < 2:
        raise InvalidInputError("Program must contain at least 2 characters.")

    return student_id, name, email, program
