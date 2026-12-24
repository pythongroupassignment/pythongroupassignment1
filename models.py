class Student:
    def __init__(self, student_id, name, email, program):
        self.student_id = student_id.strip()
        self.name = name.strip()
        self.email = email.strip()
        self.program = program.strip()

    def to_tuple(self):
        return (self.student_id, self.name, self.email, self.program)
