"""Logger implementation."""

from logging import Logger
from typing import Final, LiteralString

from src.internals.core.ports.loggers.log import LoggerBase


class StdLogger(LoggerBase):
    """Implementation of a logger utilizing the standard library."""

    __slots__ = ("_logger",)

    CALLER_STACK_LEVEL: Final = 2

    def __init__(self, logger: Logger, /) -> None:
        """
        StdLogger constructor.

        Args:
            logger (Logger): Standard library logger instance.
        """
        super().__init__()
        self._logger = logger

    def debug(self, msg: LiteralString, /, *args: object) -> None:
        """
        Log message with debug level.

        Args:
            msg (str): Message.
            *args (object): Message arguments.
        """
        self._logger.debug(msg, *args, stacklevel=self.CALLER_STACK_LEVEL)

    def info(self, msg: LiteralString, /, *args: object) -> None:
        """
        Log message with info level.

        Args:
            msg (str): Message.
            *args (object): Message arguments.
        """
        self._logger.info(msg, *args, stacklevel=self.CALLER_STACK_LEVEL)

    def warn(self, msg: LiteralString, /, *args: object) -> None:
        """
        Log message with warning level.

        Args:
            msg (str): Message.
            *args (object): Message arguments.
        """
        self._logger.warning(msg, *args, stacklevel=self.CALLER_STACK_LEVEL)

    def error(
        self, msg: LiteralString, /, *args: object, exc: Exception | None = None
    ) -> None:
        """
        Log message with error level.

        Args:
            msg (str): Message.
            *args (object): Message arguments.
            exc (Exception | None): Exception.
        """
        self._logger.error(msg, *args, exc_info=exc, stacklevel=self.CALLER_STACK_LEVEL)

    def critical(
        self, msg: LiteralString, /, *args: object, exc: Exception | None = None
    ) -> None:
        """
        Log message with critical level.

        Args:
            msg (str): Message.
            *args (object): Message arguments.
            exc (Exception | None): Exception.
        """
        self._logger.critical(
            msg, *args, exc_info=exc, stacklevel=self.CALLER_STACK_LEVEL
        )
