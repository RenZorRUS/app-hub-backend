"""Contains token constants of the Tic Tac Toe application."""

from enum import StrEnum


class TokenType(StrEnum):
    """Token types."""

    ACCESS = "access"
    REFRESH = "refresh"
