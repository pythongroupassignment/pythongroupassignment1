class RegistrationError(Exception):
    """Base class for expected registration-system errors."""


class AuthenticationError(RegistrationError):
    pass


class AuthorizationError(RegistrationError):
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
