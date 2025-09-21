"""Contains the user exceptions of the Tic Tac Toe application."""

from collections.abc import Sequence
from typing import Self


class UserAlreadyExistsError(Exception):
    """User already exists erorr."""

    __slots__ = ("message",)

    def __init__(self: Self, message: str, /) -> None:
        """Initialize the user already exists error."""
        super().__init__(message)
        self.message = message


class UserValidationError(Exception):
    """User validation error."""

    __slots__ = ("errors", "message")

    def __init__(self: Self, message: str, errors: Sequence[Exception], /) -> None:
        """Initialize the user validation error."""
        super().__init__(message)
        self.message = message
        self.errors = errors
