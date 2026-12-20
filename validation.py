"""Check student information."""


def validate_student(student_id, name, email, program):
    student_id = student_id.strip()
    name = name.strip()
    email = email.strip()
    program = program.strip()
    if not all((student_id, name, email, program)):
        raise ValueError("All fields are required.")
    if not 2 <= len(student_id) <= 20:
        raise ValueError("Student ID must have 2 to 20 characters.")
    if not all(c.isascii() and (c.isalnum() or c in "_-") for c in student_id):
        raise ValueError("Use letters, numbers, underscores or hyphens for ID.")
    if len(name) < 2 or len(program) < 2:
        raise ValueError("Name and program must have at least 2 characters.")
    if email.count("@") != 1 or any(c.isspace() for c in email):
        raise ValueError("Enter a valid email address.")
    user, domain = email.split("@")
    if not user or "." not in domain or not all(domain.split(".")):
        raise ValueError("Enter a valid email address.")
    return student_id, name, email, program
