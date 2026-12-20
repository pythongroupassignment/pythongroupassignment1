"""Error messages without defining custom exception classes."""


def error_message(error):
    if isinstance(error, FileNotFoundError):
        return "File not found."
    if isinstance(error, PermissionError):
        return "Permission denied. Close the file and try again."
    return str(error)
