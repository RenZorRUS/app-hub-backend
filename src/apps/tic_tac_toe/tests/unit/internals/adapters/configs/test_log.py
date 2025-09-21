"""Contains unit tests for Tic Tac Toe internal/adapters/configs/log.py module."""

import logging
from logging import (
    CRITICAL,
    DEBUG,
    ERROR,
    FATAL,
    INFO,
    NOTSET,
    WARN,
    WARNING,
    Formatter,
    Logger,
    StreamHandler,
    getLevelNamesMapping,
)
from sys import stderr
from typing import Any, Final, Self, cast
from unittest.mock import MagicMock, patch

import pytest
from tic_tac_toe.internals.adapters.configs.log import (
    LogLevelNameToInt,
    _build_console_handler,
    _build_formatter,
    _build_server_formatter_config,
    _build_server_handler_config,
    build_server_log_config,
    build_std_logger,
    map_to_log_level,
    reduce_collected_log_info,
)
from tic_tac_toe.internals.adapters.consts.log import LogFormat
from tic_tac_toe.internals.adapters.loggers.std_log import StdLogger
from tic_tac_toe.internals.core.consts.app import AppMode

LOG_MODULE_PATCH_PATH: Final = "tic_tac_toe.internals.adapters.configs.log"


class TestReduceCollectedLogInfo:
    """Test cases for reduce_collected_log_info function."""

    def test_reduce_collected_log_info_sets_attributes(self: Self) -> None:
        """Test reduce_collected_log_info sets all expected attributes."""
        original_srcfile: str | None = logging._srcfile  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        original_log_threads: bool = logging.logThreads
        original_log_processes: bool = logging.logProcesses
        original_log_asyncio = cast("bool", logging.logAsyncioTasks)  # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]
        original_log_multiprocessing: bool = logging.logMultiprocessing

        try:
            reduce_collected_log_info()

            assert logging._srcfile is None  # pyright: ignore[reportPrivateUsage] # noqa: SLF001
            assert logging.logThreads is False
            assert logging.logProcesses is False
            assert logging.logAsyncioTasks is False  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]
            assert logging.logMultiprocessing is False
        finally:
            logging._srcfile = original_srcfile  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
            logging.logThreads = original_log_threads
            logging.logProcesses = original_log_processes
            logging.logAsyncioTasks = original_log_asyncio  # pyright: ignore[reportAttributeAccessIssue]
            logging.logMultiprocessing = original_log_multiprocessing


class TestMapToLogLevel:
    """Test cases for map_to_log_level function."""

    @pytest.mark.parametrize(
        ("log_level", "expected_level"),
        [
            ("NOTSET", NOTSET),
            ("Notset", NOTSET),
            ("notset", NOTSET),
            ("DEBUG", DEBUG),
            ("Debug", DEBUG),
            ("debug", DEBUG),
            ("INFO", INFO),
            ("Info", INFO),
            ("info", INFO),
            ("WARNING", WARNING),
            ("Warning", WARNING),
            ("warning", WARNING),
            ("WARN", WARN),  # noqa: LOG009
            ("Warn", WARN),  # noqa: LOG009
            ("warn", WARN),  # noqa: LOG009
            ("ERROR", ERROR),
            ("Error", ERROR),
            ("error", ERROR),
            ("FATAL", FATAL),
            ("Fatal", FATAL),
            ("fatal", FATAL),
            ("CRITICAL", CRITICAL),
            ("Critical", CRITICAL),
            ("critical", CRITICAL),
        ],
    )
    def test_map_to_log_level_known_levels(
        self: Self, log_level: str, expected_level: int
    ) -> None:
        """Test map_to_log_level with known log levels (case insensitive)."""
        result = map_to_log_level(log_level)
        assert result == expected_level

    @pytest.mark.parametrize(
        "unknown_log_level",
        [
            "UNKNOWN",
            "TRACE",
            "VERBOSE",
            "",
            "ATrace",
        ],
    )
    def test_map_to_log_level_unknown_level_raises_value_error(
        self: Self, unknown_log_level: str
    ) -> None:
        """Test map_to_log_level raises ValueError for unknown levels."""
        level_mapping: LogLevelNameToInt = getLevelNamesMapping()
        valid_log_levels = ", ".join(level_mapping.keys())
        error_cause_msg = unknown_log_level.upper()
        error_msg = (
            f"Unknown log level: '{unknown_log_level}'. "
            f"Valid values are: '{valid_log_levels}'."
        )

        with pytest.raises(ValueError, match=error_msg) as exc_info:
            map_to_log_level(unknown_log_level)

        assert isinstance(exc_info.value.__cause__, KeyError)
        assert error_cause_msg in str(exc_info.value.__cause__)


class TestBuildFormatter:
    """Test cases for build_formatter function."""

    @pytest.mark.parametrize(
        ("app_mode", "expected_formatter"),
        [
            (
                AppMode.PROD,
                Formatter(LogFormat.PROD, LogFormat.DATE, LogFormat.STYLE.value),
            ),
            (
                AppMode.DEV,
                Formatter(LogFormat.DEV, LogFormat.DATE, LogFormat.STYLE.value),
            ),
            (
                AppMode.TEST,
                Formatter(LogFormat.DEV, LogFormat.DATE, LogFormat.STYLE.value),
            ),
        ],
    )
    def test_build_formatter_prod_mode(
        self: Self, app_mode: AppMode, expected_formatter: Formatter
    ) -> None:
        """Test build_formatter with production, development, and test mode."""
        formatter = _build_formatter(app_mode)

        assert isinstance(formatter, Formatter)
        assert formatter._fmt == expected_formatter._fmt  # noqa: SLF001
        assert formatter.datefmt == expected_formatter.datefmt
        assert formatter._style.default_format == expected_formatter._style.default_format  # noqa: SLF001


class TestBuildConsoleHandler:
    """Test cases for build_console_handler function."""

    BUILD_FORMATTER_PATCH_PATH = f"{LOG_MODULE_PATCH_PATH}.build_formatter"
    STREAM_HANDLER_PATCH_PATH = f"{LOG_MODULE_PATCH_PATH}.StreamHandler"

    @patch(STREAM_HANDLER_PATCH_PATH, spec=StreamHandler)
    @patch(BUILD_FORMATTER_PATCH_PATH, spec=_build_formatter)
    def test_build_console_handler_calls_build_formatter(
        self: Self, mock_build_formatter: MagicMock, mock_stream_handler: MagicMock
    ) -> None:
        """
        Test build_console_handler.

        Calls build_formatter.
        Sets level and formatter correctly.
        Uses stderr stream.
        """
        app_mode = AppMode.DEV
        log_level = logging.INFO

        mock_handler = MagicMock(spec=StreamHandler)
        mock_stream_handler.return_value = mock_handler

        mock_formatter = MagicMock(spec=Formatter)
        mock_build_formatter.return_value = mock_formatter

        mock_handler_set_level: MagicMock = mock_handler.setLevel
        mock_handler_set_level.return_value = None
        mock_handler_set_formatter: MagicMock = mock_handler.setFormatter
        mock_handler_set_formatter.return_value = None

        handler = _build_console_handler(app_mode, log_level)

        assert handler == mock_handler
        mock_stream_handler.assert_called_once_with(stderr)
        mock_build_formatter.assert_called_once_with(app_mode)
        mock_handler_set_level.assert_called_once_with(log_level)
        mock_handler_set_formatter.assert_called_once_with(mock_formatter)


class TestBuildServerFormatterConfig:
    """Test cases for build_server_formatter_config function."""

    @pytest.mark.parametrize(
        ("log_format", "formatter_class", "log_format_style"),
        [
            (LogFormat.HTTP_ACCESS_PROD, None, None),
            (LogFormat.HTTP_ACCESS_DEV, "mypackage.CustomFormatter", None),
            (LogFormat.PROD, LogFormat.APP_LOG_FORMATTER, None),
            (LogFormat.DEV, LogFormat.APP_LOG_FORMATTER, LogFormat.STYLE),
        ],
    )
    def test_build_server_formatter_config_default_formatter_class(
        self: Self,
        log_format: str,
        formatter_class: str | None,
        log_format_style: str | None,
    ) -> None:
        """
        Test build_server_formatter_config with.

        Default values.
        Custom formatter class.
        Different log formats.
        """
        formatter_class_or_default = (
            formatter_class if formatter_class else LogFormat.APP_LOG_FORMATTER
        )
        format_style_or_default = (
            log_format_style if log_format_style else LogFormat.STYLE
        )

        config = _build_server_formatter_config(
            log_format, formatter_class_or_default, format_style_or_default
        )

        assert config == {
            "()": formatter_class_or_default,
            "format": log_format,
            "datefmt": LogFormat.DATE,
            "style": format_style_or_default,
        }


class TestBuildServerHandlerConfig:
    """Test cases for build_server_handler_config function."""

    @pytest.mark.parametrize(
        "formatter_name",
        [
            LogFormat.SERVER_LOG_NAME,
            LogFormat.HTTP_LOG_NAME,
            "custom_formatter",
            "test_formatter_123",
        ],
    )
    def test_build_server_handler_config_returns_correct_structure(
        self: Self, formatter_name: str
    ) -> None:
        """Test build_server_handler_config returns correct dictionary structure."""
        config = _build_server_handler_config(formatter_name)

        assert config == {
            "formatter": formatter_name,
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stderr",
        }


class TestBuildServerLogConfig:
    """Test cases for build_server_log_config function."""

    @pytest.mark.parametrize(
        ("app_mode", "log_level"),
        [
            (AppMode.PROD, INFO),
            (AppMode.DEV, DEBUG),
            (AppMode.TEST, WARNING),
        ],
    )
    def test_build_server_log_config_dev_mode(
        self: Self, app_mode: AppMode, log_level: int
    ) -> None:
        """Test build_server_log_config with production, development and test mode."""
        is_prod = app_mode is AppMode.PROD
        server_log_format = LogFormat.PROD if is_prod else LogFormat.DEV
        http_access_log_format = (
            LogFormat.HTTP_ACCESS_PROD if is_prod else LogFormat.HTTP_ACCESS_DEV
        )

        config = build_server_log_config(app_mode, log_level)

        formatters: dict[str, Any] = config["formatters"]
        handlers: dict[str, Any] = config["handlers"]
        loggers: dict[str, Any] = config["loggers"]

        # Check basic structure
        assert config["version"] == 1
        assert config["disable_existing_loggers"] is False
        assert isinstance(formatters, dict)
        assert isinstance(handlers, dict)
        assert isinstance(loggers, dict)

        # Check formatters
        assert isinstance(formatters[LogFormat.SERVER_LOG_NAME], dict)
        assert isinstance(formatters[LogFormat.HTTP_LOG_NAME], dict)
        assert formatters[LogFormat.SERVER_LOG_NAME]["format"] == server_log_format
        assert formatters[LogFormat.HTTP_LOG_NAME]["format"] == http_access_log_format

        # Check handlers
        assert isinstance(handlers[LogFormat.SERVER_LOG_NAME], dict)
        assert isinstance(handlers[LogFormat.HTTP_LOG_NAME], dict)

        # Check loggers
        uvicorn_loggers = loggers["uvicorn"]
        uvicorn_error_loggers = loggers["uvicorn.error"]
        uvicorn_access_loggers = loggers["uvicorn.access"]

        assert isinstance(uvicorn_loggers, dict)
        assert isinstance(uvicorn_error_loggers, dict)
        assert isinstance(uvicorn_access_loggers, dict)

        # Check logger configurations
        assert uvicorn_loggers["level"] == log_level
        assert uvicorn_loggers["propagate"] is False
        assert uvicorn_loggers["handlers"] == [LogFormat.SERVER_LOG_NAME]

        assert uvicorn_error_loggers["level"] == log_level
        assert uvicorn_error_loggers["propagate"] is False
        assert uvicorn_error_loggers["handlers"] == [LogFormat.SERVER_LOG_NAME]

        assert uvicorn_access_loggers["level"] == log_level
        assert uvicorn_access_loggers["propagate"] is False
        assert uvicorn_access_loggers["handlers"] == [LogFormat.HTTP_LOG_NAME]


class TestBuildStdLogger:
    """Test cases for build_std_logger function."""

    GET_LOGGER_PATCH = f"{LOG_MODULE_PATCH_PATH}.getLogger"
    BUILD_CONSOLE_HANDLER_PATCH = f"{LOG_MODULE_PATCH_PATH}.build_console_handler"

    @pytest.mark.parametrize(
        ("app_mode", "log_level"),
        [
            (AppMode.PROD, logging.DEBUG),
            (AppMode.DEV, logging.INFO),
            (AppMode.TEST, logging.WARNING),
        ],
    )
    @patch(GET_LOGGER_PATCH)
    @patch(BUILD_CONSOLE_HANDLER_PATCH)
    def test_build_std_logger_calls_dependencies(
        self: Self,
        mock_build_console_handler: MagicMock,
        mock_get_logger: MagicMock,
        app_mode: AppMode,
        log_level: int,
    ) -> None:
        """Test build_std_logger calls all required dependencies."""
        # Setup mocks
        mock_logger = MagicMock(Logger)
        mock_console_handler = MagicMock(StreamHandler)

        mock_get_logger.return_value = mock_logger
        mock_build_console_handler.return_value = mock_console_handler

        mock_logger_set_level: MagicMock = mock_logger.setLevel
        mock_logger_set_level.return_value = None

        mock_logger_add_handler: MagicMock = mock_logger.addHandler
        mock_logger_add_handler.return_value = None

        # Run function
        result = build_std_logger(app_mode, log_level)

        # Verify calls
        assert isinstance(result, StdLogger)
        assert result._log is mock_logger  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
        assert isinstance(mock_get_logger.call_args.args[0], str)
        mock_build_console_handler.assert_called_once_with(app_mode, log_level)
        mock_logger_set_level.assert_called_once_with(log_level)
        mock_logger_add_handler.assert_called_once_with(mock_console_handler)
        mock_logger.propagate = False
