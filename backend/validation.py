from exceptions import InvalidInputError


class StudentValidator:
    @staticmethod
    def validate_student_id(value):
        student_id = str(value or "").strip()
        if not student_id:
            raise InvalidInputError("Student ID is required.")
        return student_id

    @staticmethod
    def validate_name(value):
        name = str(value or "").strip()
        if not name:
            raise InvalidInputError("Student name is required.")
        return name

    @staticmethod
    def validate_email(value):
        email = str(value or "").strip()
        if not email or "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            raise InvalidInputError("Enter a valid email address.")
        return email

    @staticmethod
    def validate_program(value):
        program = str(value or "").strip()
        if not program:
            raise InvalidInputError("Program is required.")
        return program

    @staticmethod
    def validate_password(value):
        password = str(value or "")
        if len(password) < 6:
            raise InvalidInputError("Password must be at least 6 characters long.")
        return password

    @staticmethod
    def validate_cgpa(value):
        try:
            number = float(value)
        except (TypeError, ValueError):
            raise InvalidInputError("CGPA must be a number.")
        if not 0.0 <= number <= 4.0:
            raise InvalidInputError("CGPA must be between 0.00 and 4.00.")
        return round(number, 2)


def validate_student_data(data):
    student_id = StudentValidator.validate_student_id(data.get("student_id"))
    name = StudentValidator.validate_name(data.get("name", data.get("full_name")))
    email = StudentValidator.validate_email(data.get("email"))
    program = StudentValidator.validate_program(data.get("program"))
    return student_id, name, email, program


def validate_student(student):
    validate_student_data({
        "student_id": student.student_id,
        "name": student.name,
        "email": student.email,
        "program": student.program,
    })


def validate_cgpa(value):
    return StudentValidator.validate_cgpa(value)
