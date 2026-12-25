class RegistrationError(Exception):
<<<<<<< HEAD
    """Base error for registration operations."""
=======
    pass
>>>>>>> origin/main

class DuplicateStudentError(RegistrationError):
    pass

class StudentNotFoundError(RegistrationError):
    pass

class InvalidInputError(RegistrationError):
    pass

<<<<<<< HEAD
class AuthenticationError(RegistrationError):
    pass

class AuthorizationError(RegistrationError):
    pass

class FileStorageError(RegistrationError):
    pass


def error_message(error):
    if isinstance(error, FileNotFoundError):
        return "File not found."
    if isinstance(error, PermissionError):
        return "Permission denied. Close the file and try again."
    if isinstance(error, RegistrationError):
        return str(error)
    return "An unexpected error occurred."
=======
class FileStorageError(RegistrationError):
    pass

def error_message(error):
    return str(error)
>>>>>>> origin/main
