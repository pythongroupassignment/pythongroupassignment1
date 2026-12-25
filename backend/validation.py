from exceptions import InvalidInputError


def validate_student_data(data):
    student_id = str(data.get("student_id", "")).strip()
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    program = str(data.get("program", "")).strip()

    if not all((student_id, name, email, program)):
        raise InvalidInputError("Student ID, name, email and program are required.")
    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        raise InvalidInputError("Enter a valid email address.")
    return student_id, name, email, program


def validate_student(student):
    validate_student_data({
        "student_id": student.student_id,
        "name": student.name,
        "email": student.email,
        "program": student.program,
    })


def validate_cgpa(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise InvalidInputError("CGPA must be a number.")
    if not 0.0 <= number <= 4.0:
        raise InvalidInputError("CGPA must be between 0.00 and 4.00.")
    return round(number, 2)
