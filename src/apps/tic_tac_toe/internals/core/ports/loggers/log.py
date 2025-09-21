"""Logger abstractions."""

from abc import ABC, abstractmethod


class LoggerBase(ABC):
    """Logger abstract class."""

    @abstractmethod
    def debug(self, msg: str, /, *args: object) -> None:
        """Log message with debug level."""
        raise NotImplementedError

    @abstractmethod
    def info(self, msg: str, /, *args: object) -> None:
        """Log message with info level."""
        raise NotImplementedError

    @abstractmethod
    def warning(self, msg: str, /, *args: object) -> None:
        """Log message with warning level."""
        raise NotImplementedError

    @abstractmethod
    def error(self, msg: str, /, *args: object, exc: Exception | None = None) -> None:
        """Log message with error level."""
        raise NotImplementedError

    @abstractmethod
    def exception(self, msg: str, /, *args: object, exc: Exception | None = None) -> None:
        """Log message with exception level."""
        raise NotImplementedError

    @abstractmethod
    def critical(self, msg: str, /, *args: object, exc: Exception | None = None) -> None:
        """Log message with critical level."""
        raise NotImplementedError
