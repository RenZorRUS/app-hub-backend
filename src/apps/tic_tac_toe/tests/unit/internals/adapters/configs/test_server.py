"""Contains unit tests for Tic Tac Toe internal/adapters/configs/server.py module."""

from functools import cache
from logging import CRITICAL, DEBUG, ERROR, FATAL, INFO, NOTSET, WARNING
from typing import Final, Self, cast
from unittest.mock import MagicMock, patch

import pytest
from faker import Faker
from fastapi import FastAPI
from tic_tac_toe.internals.adapters.configs.openapi import (
    get_swagger_ui_params,
    get_tags_metadata,
)
from tic_tac_toe.internals.adapters.configs.server import (
    BaseDict,
    build_app,
    build_univcorn_config,
    build_uvicorn_server,
    map_to_port,
    validate_server_port,
)
from tic_tac_toe.internals.adapters.consts.server import HttpServer
from tic_tac_toe.internals.core.consts.app import AppMode
from tic_tac_toe.internals.core.domains.configs.app import (
    AppConfig,
    AppContact,
    AppLicense,
)
from uvicorn import Config

SERVER_MODULE_PATCH_PATH: Final = "tic_tac_toe.internals.adapters.configs.server"


def _build_random_app_config() -> AppConfig:
    """Build an instance of AppConfig with random values for testing."""
    faker = _build_faker()

    version = f"{faker.random_digit()}.{faker.random_digit()}.{faker.random_digit()}"
    mode = faker.random_element((AppMode.PROD, AppMode.DEV, AppMode.TEST))
    log_level = faker.random_element(
        (
            CRITICAL,
            FATAL,
            ERROR,
            WARNING,
            INFO,
            DEBUG,
            NOTSET,
        )
    )

    return AppConfig(
        path_prefix=f"/{faker.uri_path()}",
        version=version,
        host=faker.hostname(),
        port=faker.port_number(),
        mode=mode,
        title=faker.color_name(),
        summary=faker.text(50),
        description=faker.text(100),
        openapi_url=f"/{faker.uri_path()}",
        swagger_ui_url=f"/{faker.uri_path()}",
        redoc_url=f"/{faker.uri_path()}",
        log_level=log_level,
        worker_processes=faker.random_digit_not_null(),
        max_concurrent_connections=faker.random_digit_not_null(),
        recycle_worker_after_requests=faker.random_digit_not_null(),
        contact=_build_random_app_contact(faker),
        license=_build_random_app_license(faker),
    )


@cache
def _build_faker() -> Faker:
    """Build a Faker instance."""
    faker = Faker("en_US", use_weighting=False)
    faker.seed_instance(1)
    return faker


def _build_random_app_contact(base_faker: Faker | None = None) -> AppContact:
    """Build an instance of AppContact with random values for testing."""
    faker = base_faker if base_faker else _build_faker()
    return AppContact(
        name=faker.name(),
        url=faker.uri(),
        email=faker.email(),
    )


def _build_random_app_license(base_faker: Faker | None = None) -> AppLicense:
    """Build an instance of AppLicense with random values for testing."""
    faker = base_faker if base_faker else _build_faker()
    return AppLicense(
        name=faker.name(),
        url=faker.uri(),
    )


class TestValidateServerPort:
    """Test cases for validate_server_port function."""

    ERROR_MSG: Final = (
        "The port must be an integer in the range "
        f"from {HttpServer.MIN_PORT} to {HttpServer.MAX_PORT}."
    )

    @pytest.mark.parametrize(
        "valid_port",
        [
            HttpServer.MIN_PORT,
            HttpServer.MIN_PORT + 1,
            8000,
            8080,
            HttpServer.MAX_PORT - 1,
            HttpServer.MAX_PORT,
        ],
    )
    def test_validate_server_port_valid_range(self: Self, valid_port: int) -> None:
        """Test validate_server_port with valid port numbers."""
        # Should not raise any exception
        validate_server_port(valid_port)

    @pytest.mark.parametrize(
        "invalid_port",
        [
            HttpServer.MIN_PORT - 1,
            -1,
            0,
            HttpServer.MAX_PORT + 1,
            99999,
        ],
    )
    def test_validate_server_port_invalid_range(self: Self, invalid_port: int) -> None:
        """Test validate_server_port with invalid port numbers."""
        with pytest.raises(ValueError, match=self.ERROR_MSG):
            validate_server_port(invalid_port)


class TestMapToPort:
    """Test cases for map_to_port function."""

    @pytest.mark.parametrize(
        ("valid_input", "expected_port"),
        [("8000", 8000), ("8080", 8080), ("1", 1), ("65535", 65535)],
    )
    def test_map_to_port_valid_integer_string(
        self: Self, valid_input: str, expected_port: int
    ) -> None:
        """Test map_to_port with valid integer strings."""
        result = map_to_port(valid_input)
        assert result == expected_port

    @pytest.mark.parametrize(
        "invalid_input",
        ["abc", "1.5", "3.14", "", " ", "not_a_number"],
    )
    def test_map_to_port_invalid_string_raises_value_error(
        self: Self, invalid_input: str
    ) -> None:
        """Test map_to_port raises ValueError for invalid strings."""
        error_msg = f"HTTP server port '{invalid_input}' is invalid."
        error_cause_msg = f"invalid literal for int() with base 10: '{invalid_input}'"

        with pytest.raises(ValueError, match=error_msg) as exc_info:
            map_to_port(invalid_input)

        assert isinstance(exc_info.value.__cause__, ValueError)
        assert str(exc_info.value.__cause__) == error_cause_msg


class TestBuildApp:
    """Test cases for build_app function."""

    INCLUDE_ALL_ROUTERS_PATCH_PATH = f"{SERVER_MODULE_PATCH_PATH}.include_all_routers"

    @pytest.mark.parametrize(
        "app_config",
        [
            _build_random_app_config(),
            _build_random_app_config(),  # noqa: PT014
            _build_random_app_config(),  # noqa: PT014
        ],
    )
    @patch(INCLUDE_ALL_ROUTERS_PATCH_PATH)
    def test_build_app_dev_mode(
        self: Self,
        mock_include_all_routers: MagicMock,
        app_config: AppConfig,
    ) -> None:
        """Test build_app in production, development and test mode."""
        # Setup mocks
        is_not_prod = app_config.mode is not AppMode.PROD

        openapi_url = app_config.openapi_url if is_not_prod else None
        docs_url = app_config.swagger_ui_url if is_not_prod else None
        redoc_url = app_config.redoc_url if is_not_prod else None
        swagger_ui_parameters = (
            cast("BaseDict", get_swagger_ui_params()) if is_not_prod else None
        )
        openapi_tags = (
            cast("list[BaseDict]", get_tags_metadata()) if is_not_prod else None
        )

        mock_include_all_routers.return_value = None

        app = build_app(app_config)

        assert isinstance(app, FastAPI)
        assert app.debug is is_not_prod
        assert app.title == app_config.title
        assert app.summary == app_config.summary
        assert app.description == app_config.description
        assert app.version == app_config.version
        assert app.openapi_tags == openapi_tags
        assert app.openapi_url == openapi_url
        assert app.docs_url == docs_url
        assert app.redoc_url == redoc_url
        assert app.swagger_ui_parameters == swagger_ui_parameters
        assert app.contact == app_config.contact.to_dict_or_none()
        assert app.license_info == app_config.license.to_dict_or_none()

        assert mock_include_all_routers.call_args.args == (app, app_config.path_prefix)


class TestBuildUnivcornConfig:
    """Test cases for build_univcorn_config function."""

    BUILD_SERVER_LOG_CONFIG_PATCH_PATH = (
        f"{SERVER_MODULE_PATCH_PATH}.build_server_log_config"
    )

    @pytest.mark.parametrize(
        "app_config",
        [
            _build_random_app_config(),
            _build_random_app_config(),  # noqa: PT014
            _build_random_app_config(),  # noqa: PT014
        ],
    )
    @patch(BUILD_SERVER_LOG_CONFIG_PATCH_PATH)
    def test_build_univcorn_config_creates_config(
        self: Self, mock_build_server_log_config: MagicMock, app_config: AppConfig
    ) -> None:
        """Test build_univcorn_config creates Config with correct parameters."""
        server_log_config = {"version": 1}
        mock_app = MagicMock(spec=FastAPI)

        mock_build_server_log_config.return_value = server_log_config

        config = build_univcorn_config(app_config, mock_app)

        assert isinstance(config, Config)
        assert config.app == mock_app
        assert config.host == app_config.host
        assert config.port == app_config.port
        assert config.loop == "uvloop"
        assert config.http == "httptools"
        assert config.ws == "websockets"
        assert config.lifespan == "auto"
        assert config.log_level == app_config.log_level
        assert config.interface == "asgi3"
        assert config.workers == app_config.worker_processes
        assert config.limit_concurrency == app_config.max_concurrent_connections
        assert config.limit_max_requests == app_config.recycle_worker_after_requests

        mock_build_server_log_config.assert_called_once_with(
            app_config.mode, app_config.log_level
        )


class TestBuildUvicornServer:
    """Test cases for build_uvicorn_server function."""

    BUILD_UNIVCORN_CONFIG_PATCH_PATH: Final = (
        f"{SERVER_MODULE_PATCH_PATH}.build_univcorn_config"
    )

    @patch(BUILD_UNIVCORN_CONFIG_PATCH_PATH)
    def test_build_uvicorn_server_creates_server(
        self: Self, mock_build_univcorn_config: MagicMock
    ) -> None:
        """Test build_uvicorn_server creates Server with correct config."""
        app_config = _build_random_app_config()
        mock_config = MagicMock(spec=Config)
        mock_app = MagicMock(spec=FastAPI)

        mock_build_univcorn_config.return_value = mock_config

        server = build_uvicorn_server(app_config, mock_app)

        assert server.config == mock_config
        mock_build_univcorn_config.assert_called_once_with(app_config, mock_app)
