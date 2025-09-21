"""Contains the database exceptions of the Tic Tac Toe application."""

from typing import Self


class DatabaseError(Exception):
    """Database error."""

    __slots__ = ("message",)

    def __init__(self: Self, message: str, /) -> None:
        """Initialize the database error."""
        super().__init__(message)
        self.message = message


class QueryError(Exception):
    """Query error."""

    __slots__ = ("message",)

    def __init__(self: Self, message: str, /) -> None:
        """Initialize the query error."""
        super().__init__(message)
        self.message = message
