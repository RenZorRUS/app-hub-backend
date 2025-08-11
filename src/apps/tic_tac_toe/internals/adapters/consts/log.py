"""Logger constants."""

from enum import StrEnum


class LogFormat(StrEnum):
    """Log format."""

    # Log format configurations
    STYLE = "{"
    DATE = "%Y-%m-%dT%H:%M:%S"

    # Log formats
    PROD = "{asctime}.{msecs:g} - {levelname} - {message}"
    DEV = (
        "{asctime}.{msecs:g} - {levelname} - {filename}:{lineno} - {funcName}() "
        "- PID: {process} - TID: {thread} - ATID: {taskName} - {message}"
    )
    HTTP_ACCESS_PROD = (
        "{asctime}.{msecs:g} - {levelname} - "
        "{client_addr} - {request_line} - {status_code}"
    )
    HTTP_ACCESS_DEV = (
        "{asctime}.{msecs:g} - {levelname} - {filename}:{lineno} - {funcName}() "
        "- PID: {process} - TID: {thread} - ATID: {taskName} "
        "- {client_addr} - {request_line} - {status_code}"
    )

    # Logger classes
    APP_LOG_FORMATTER = "logging.Formatter"
    HTTP_ACCESS_FORMATTER = "uvicorn.logging.AccessFormatter"

    # Logger names
    SERVER_LOG_NAME = "server"
    HTTP_LOG_NAME = "http"
