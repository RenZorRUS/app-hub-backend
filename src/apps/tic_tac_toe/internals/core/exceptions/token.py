"""Contains the token exceptions of the Tic Tac Toe application."""

from typing import Self


class TokenTypeMismatchError(BaseException):
    """Token type mismatch exception."""

    __slots__ = ("message",)

    def __init__(self: Self, message: str, /) -> None:
        """Initialize the database error."""
        super().__init__(message)
        self.message = message
