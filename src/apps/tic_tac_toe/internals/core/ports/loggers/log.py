"""Logger abstractions."""

from abc import ABC, abstractmethod
from typing import LiteralString


class LoggerBase(ABC):
    """Logger abstract class."""

    @abstractmethod
    def debug(self, msg: LiteralString, /, *args: object) -> None:
        """Log message with debug level."""
        raise NotImplementedError

    @abstractmethod
    def info(self, msg: LiteralString, /, *args: object) -> None:
        """Log message with info level."""
        raise NotImplementedError

    @abstractmethod
    def warn(self, msg: LiteralString, /, *args: object) -> None:
        """Log message with warning level."""
        raise NotImplementedError

    @abstractmethod
    def error(
        self, msg: LiteralString, /, *args: object, exc: Exception | None = None
    ) -> None:
        """Log message with error level."""
        raise NotImplementedError

    @abstractmethod
    def critical(
        self, msg: LiteralString, /, *args: object, exc: Exception | None = None
    ) -> None:
        """Log message with critical level."""
        raise NotImplementedError
