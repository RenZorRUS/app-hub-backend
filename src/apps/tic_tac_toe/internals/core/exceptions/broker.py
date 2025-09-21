"""Contains the message broker exceptions of the Tic Tac Toe application."""

from typing import Self


class PublishMessageError(Exception):
    """Publish message error."""

    __slots__ = ("message",)

    def __init__(self: Self, message: str, /) -> None:
        """Initialize the publish message error."""
        super().__init__(message)
        self.message = message
