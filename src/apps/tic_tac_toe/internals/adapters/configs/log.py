"""Logic for logger configuration."""

import logging
from functools import cache
from logging import (
    Formatter,
    StreamHandler,
    getLevelNamesMapping,
    getLogger,
)
from sys import stderr
from typing import Any

from tic_tac_toe.internals.adapters.consts.log import LogFormat
from tic_tac_toe.internals.core.consts.app import AppMode
from tic_tac_toe.internals.core.loggers.std_log import StdLogger

type LogLevelNameToInt = dict[str, int]
type DictStr = dict[str, str]


@cache
def build_std_logger(mode: AppMode, log_level: int, /) -> StdLogger:
    """
    Build logger instance utilizing the standard library.

    Args:
        mode (AppMode): Application mode.
        log_level (int): Log level.

    Returns:
        Logger: Logger instance.
    """
    logger = getLogger(__name__)
    console_handler = _build_console_handler(mode, log_level)

    logger.setLevel(log_level)
    logger.addHandler(console_handler)
    logger.propagate = False

    return StdLogger(logger)


def reduce_collected_log_info() -> None:
    """
    Reduce information collected by logger.

    More details at https://docs.python.org/3/howto/logging.html#optimization.
    """
    logging._srcfile = None  # pyright: ignore[reportPrivateUsage] # noqa:SLF001 # avoids calling sys._getframe()
    logging.logThreads = False
    logging.logProcesses = False
    logging.logAsyncioTasks = False  # pyright: ignore[reportAttributeAccessIssue] # is known logging attribute
    logging.logMultiprocessing = False


def configure_db_loggers(mode: AppMode, log_level: int, /) -> None:
    """
    Configure database loggers.

    Args:
        mode (AppMode): Application mode.
        log_level (int): Log level.
    """
    is_prod = mode is AppMode.PROD
    formatter = _build_formatter(mode)

    engine_log = getLogger("sqlalchemy.engine")
    pool_log = getLogger("sqlalchemy.pool")
    dialects_log = getLogger("sqlalchemy.dialects")
    orm_log = getLogger("sqlalchemy.orm")

    db_logs = [engine_log, pool_log, dialects_log, orm_log]
    for log in db_logs:
        log.setLevel(log_level)
        log.propagate = False
        log.disabled = is_prod

    db_log_handlers = [handler for log in db_logs for handler in log.handlers]
    for handler in db_log_handlers:
        handler.setLevel(log_level)
        handler.setFormatter(formatter)


def map_to_log_level(log_level: str, /) -> int:
    """
    Map log level to integer value.

    Args:
        log_level (str): Log level.

    Returns:
        int: Integer value of log level.
    """
    level_mapping: LogLevelNameToInt = getLevelNamesMapping()
    level = log_level.upper()

    try:
        return level_mapping[level]
    except KeyError as error:
        valid_log_levels = ", ".join(level_mapping.keys())
        msg = f"Unknown log level: '{log_level}'. Valid values are: '{valid_log_levels}'."
        raise ValueError(msg) from error


def build_server_log_config(mode: AppMode, log_level: int, /) -> dict[str, Any]:
    """
    Build server logger configuration.

    Args:
        mode (AppMode): Application mode.
        log_level (int): Log level.

    Returns:
        dict: Server logger configuration.
    """
    is_prod = mode is AppMode.PROD
    log_format = LogFormat.PROD if is_prod else LogFormat.DEV
    http_log_format = LogFormat.HTTP_ACCESS_PROD if is_prod else LogFormat.HTTP_ACCESS_DEV

    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            LogFormat.SERVER_LOG_NAME: _build_server_formatter_config(log_format),
            LogFormat.HTTP_LOG_NAME: _build_server_formatter_config(
                http_log_format, LogFormat.HTTP_ACCESS_FORMATTER
            ),
        },
        "handlers": {
            LogFormat.SERVER_LOG_NAME: _build_server_handler_config(
                LogFormat.SERVER_LOG_NAME
            ),
            LogFormat.HTTP_LOG_NAME: _build_server_handler_config(
                LogFormat.HTTP_LOG_NAME
            ),
        },
        "loggers": {
            "uvicorn": {
                "handlers": [LogFormat.SERVER_LOG_NAME],
                "level": log_level,
                "propagate": False,
            },
            "uvicorn.error": {
                "handlers": [LogFormat.SERVER_LOG_NAME],
                "level": log_level,
                "propagate": False,
            },
            "uvicorn.access": {
                "handlers": [LogFormat.HTTP_LOG_NAME],
                "level": log_level,
                "propagate": False,
            },
        },
    }


def _build_server_handler_config(formatter_name: str, /) -> DictStr:
    """
    Build server handler configuration.

    Args:
        formatter_name (str): Formatter name.

    Returns:
        DictStr: Server handler configuration.
    """
    return {
        "formatter": formatter_name,
        "class": "logging.StreamHandler",
        "stream": "ext://sys.stderr",
    }


def _build_server_formatter_config(
    log_format: str,
    formatter_class: str = LogFormat.APP_LOG_FORMATTER,
    log_format_style: str = LogFormat.STYLE,
    /,
) -> DictStr:
    """
    Build server formatter configuration.

    Args:
        log_format (str): Log format.
        formatter_class (str): Formatter class.
        log_format_style (str): Log format style.

    Returns:
        DictStr: Server formatter configuration.
    """
    return {
        "()": formatter_class,
        "format": log_format,
        "datefmt": LogFormat.DATE,
        "style": log_format_style,
    }


def _build_console_handler(mode: AppMode, log_level: int, /) -> StreamHandler[Any]:
    """
    Build console handler.

    Args:
        mode (AppMode): Application mode.
        log_level (int): Log level.

    Returns:
        Handler: Console handler.
    """
    handler = StreamHandler(stderr)
    formatter = _build_formatter(mode)

    handler.setLevel(log_level)
    handler.setFormatter(formatter)

    return handler


def _build_formatter(mode: AppMode, /) -> Formatter:
    """
    Build logger formatter.

    Args:
        mode (AppMode): Application mode.

    Returns:
        Formatter: Formatter instance.
    """
    is_prod = mode is AppMode.PROD
    log_format = LogFormat.PROD if is_prod else LogFormat.DEV
    return Formatter(log_format, LogFormat.DATE, LogFormat.STYLE.value)
