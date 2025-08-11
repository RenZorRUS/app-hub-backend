"""Application constants."""

from enum import IntEnum


class AppMode(IntEnum):
    """Application mode."""

    PROD = 0
    DEV = 1
    TEST = 2
