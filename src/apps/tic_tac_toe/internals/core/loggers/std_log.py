"""Logger implementation."""

from logging import Logger
from typing import Final

from tic_tac_toe.internals.core.ports.loggers.log import LoggerBase


class StdLogger(LoggerBase):
    """Implementation of a logger utilizing the standard library."""

    __slots__ = ("_log",)

    CALLER_STACK_LEVEL: Final = 2

    def __init__(self, logger: Logger, /) -> None:
        """
        StdLogger constructor.

        Args:
            logger (Logger): Standard library logger instance.
        """
        super().__init__()
        self._log = logger

    def debug(self, msg: str, /, *args: object) -> None:
        """
        Log message with debug level.

        Args:
            msg (str): Message.
            *args (object): Message arguments.
        """
        self._log.debug(msg, *args, stacklevel=self.CALLER_STACK_LEVEL)

    def info(self, msg: str, /, *args: object) -> None:
        """
        Log message with info level.

        Args:
            msg (str): Message.
            *args (object): Message arguments.
        """
        self._log.info(msg, *args, stacklevel=self.CALLER_STACK_LEVEL)

    def warning(self, msg: str, /, *args: object) -> None:
        """
        Log message with warning level.

        Args:
            msg (str): Message.
            *args (object): Message arguments.
        """
        self._log.warning(msg, *args, stacklevel=self.CALLER_STACK_LEVEL)

    def error(self, msg: str, /, *args: object, exc: Exception | None = None) -> None:
        """
        Log message with error level.

        Args:
            msg (str): Message.
            *args (object): Message arguments.
            exc (Exception | None): Exception.
        """
        self._log.error(msg, *args, exc_info=exc, stacklevel=self.CALLER_STACK_LEVEL)

    def exception(self, msg: str, /, *args: object, exc: Exception | None = None) -> None:
        """
        Log message with exception level.

        Args:
            msg (str): Message.
            *args (object): Message arguments.
            exc (Exception | None): Exception.
        """
        self._log.exception(msg, *args, exc_info=exc, stacklevel=self.CALLER_STACK_LEVEL)

    def critical(self, msg: str, /, *args: object, exc: Exception | None = None) -> None:
        """
        Log message with critical level.

        Args:
            msg (str): Message.
            *args (object): Message arguments.
            exc (Exception | None): Exception.
        """
        self._log.critical(msg, *args, exc_info=exc, stacklevel=self.CALLER_STACK_LEVEL)
