"""Application-specific exceptions."""


class RegistrationError(Exception):
    """Base exception for student registration errors."""


class DuplicateStudentError(RegistrationError):
    """Raised when a student ID is already registered."""


class StudentNotFoundError(RegistrationError):
    """Raised when a requested student does not exist."""


class InvalidInputError(RegistrationError):
    """Raised when student information is invalid."""


class FileStorageError(RegistrationError):
    """Raised when student data cannot be read or written."""
