from exceptions import InvalidInputError

def validate_student(student):
    if not all(student.to_tuple()):
        raise InvalidInputError("All fields are required.")
    if "@" not in student.email:
        raise InvalidInputError("Enter a valid email address.")
