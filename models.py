"""Create and display student dictionaries."""


def create_student(student_id, name, email, program):
    return {"student_id": student_id, "name": name,
            "email": email, "program": program}


def student_to_string(student):
    return (f"ID: {student['student_id']} | Name: {student['name']} | "
            f"Email: {student['email']} | Program: {student['program']}")
