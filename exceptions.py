class RegistrationError(Exception):
    pass

class DuplicateStudentError(RegistrationError):
    pass

class StudentNotFoundError(RegistrationError):
    pass

class InvalidInputError(RegistrationError):
    pass

class FileStorageError(RegistrationError):
    pass

def error_message(error):
    return str(error)
