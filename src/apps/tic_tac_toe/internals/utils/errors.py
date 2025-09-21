"""Contains error handling utilities of Tic Tac Toe application."""

from typing import NoReturn


def raise_runtime_error(message: str, exception: Exception) -> NoReturn:
    """
    Raise a runtime error.

    Args:
        message (str): Base error message.
        exception (Exception): Exception that has been raised
    """
    stripped_msg = message.strip()
    separator = " " if stripped_msg.endswith(".") else ". "
    msg = f"{message}{separator}{exception.__class__.__name__}: {exception}"
    raise RuntimeError(msg) from exception
