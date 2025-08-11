"""Contains unit tests for App Hub Backend internal/adapters/configs/server.py module."""

import sys
from functools import cache
from logging import CRITICAL, DEBUG, ERROR, FATAL, INFO, NOTSET, WARNING
from pathlib import Path
from types import ModuleType
from typing import Final, Self, cast
from unittest.mock import MagicMock, call, patch

import pytest
from faker import Faker
from fastapi import FastAPI
from uvicorn import Config

from src.internals.adapters.configs.openapi import (
    get_swagger_ui_params,
    get_tags_metadata,
)
from src.internals.adapters.configs.server import (
    BaseDict,
    build_app,
    build_univcorn_config,
    build_uvicorn_server,
    check_or_set_apps_import_path,
    get_apps_dir_path,
    get_sub_app_path_prefix_to_mount,
    include_all_apps,
    map_to_port,
    safe_get_attribute,
    safe_import_module,
    validate_server_port,
)
from src.internals.adapters.consts.server import AppPathPrefix, HttpServer, SubApp
from src.internals.core.consts.app import AppMode
from src.internals.core.domains.configs.app import AppConfig, AppContact, AppLicense

SERVER_MODULE_PATCH_PATH: Final = "src.internals.adapters.configs.server"


def _build_random_app_config() -> AppConfig:
    """Build an instance of AppConfig with random values for testing."""
    faker = _build_faker()

    version = f"{faker.random_digit()}.{faker.random_digit()}.{faker.random_digit()}"
    mode = faker.random_element((AppMode.PROD, AppMode.DEV, AppMode.TEST))
    apps_to_include = faker.words(nb=faker.random_digit())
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
        apps_to_include=apps_to_include,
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


class TestGetAppsDirPath:
    """Test cases for get_apps_dir_path function."""

    PATH_PATCH_PATH: Final = f"{SERVER_MODULE_PATCH_PATH}.Path"

    @patch(PATH_PATCH_PATH, spec=Path)
    def test_get_apps_dir_path_exists(self: Self, mock_path: MagicMock) -> None:
        """Test get_apps_dir_path when apps directory exists."""
        mock_path_cwd_res = MagicMock(Path)
        mock_path_cwd_joinpath_res = MagicMock(Path)

        mock_path_cwd: MagicMock = mock_path.cwd
        mock_path_cwd.return_value = mock_path_cwd_res

        mock_path_cwd_joinpath: MagicMock = mock_path_cwd_res.joinpath
        mock_path_cwd_joinpath.return_value = mock_path_cwd_joinpath_res

        mock_path_cwd_joinpath_is_dir: MagicMock = mock_path_cwd_joinpath_res.is_dir
        mock_path_cwd_joinpath_is_dir.return_value = True

        result = get_apps_dir_path()

        assert result == mock_path_cwd_joinpath_res
        mock_path_cwd.assert_called_once()
        mock_path_cwd_joinpath.assert_called_once_with(SubApp.SUB_APPS_DIR_PATH)
        mock_path_cwd_joinpath_is_dir.assert_called_once()

    @patch(PATH_PATCH_PATH, spec=Path)
    def test_get_apps_dir_path_not_exist_raise_exception(
        self: Self, mock_path: MagicMock
    ) -> None:
        """
        Test get_apps_dir_path raises exception.

        When directory doesn't exist and raise_exc_if_not_exist=True.
        """
        error_msg = (
            f"Directory '{SubApp.SUB_APPS_DIR_PATH}' containing sub apps does not exist."
        )

        mock_path_cwd_res = MagicMock(Path)
        mock_path_cwd_joinpath_res = MagicMock(Path)

        mock_path_cwd: MagicMock = mock_path.cwd
        mock_path_cwd.return_value = mock_path_cwd_res

        mock_path_cwd_joinpath: MagicMock = mock_path_cwd_res.joinpath
        mock_path_cwd_joinpath.return_value = mock_path_cwd_joinpath_res

        mock_path_cwd_joinpath_is_dir: MagicMock = mock_path_cwd_joinpath_res.is_dir
        mock_path_cwd_joinpath_is_dir.return_value = False

        with pytest.raises(FileNotFoundError, match=error_msg):
            get_apps_dir_path(raise_exc_if_not_exist=True)

        mock_path_cwd.assert_called_once()
        mock_path_cwd_joinpath.assert_called_once_with(SubApp.SUB_APPS_DIR_PATH)
        mock_path_cwd_joinpath_is_dir.assert_called_once()

    @patch(PATH_PATCH_PATH, spec=Path)
    def test_get_apps_dir_path_not_exist_no_exception(
        self: Self, mock_path: MagicMock
    ) -> None:
        """
        Test get_apps_dir_path returns path.

        When directory doesn't exist and raise_exc_if_not_exist=False.
        """
        mock_path_cwd_res = MagicMock(Path)
        mock_path_cwd_joinpath_res = MagicMock(Path)

        mock_path_cwd: MagicMock = mock_path.cwd
        mock_path_cwd.return_value = mock_path_cwd_res

        mock_path_cwd_joinpath: MagicMock = mock_path_cwd_res.joinpath
        mock_path_cwd_joinpath.return_value = mock_path_cwd_joinpath_res

        mock_path_cwd_joinpath_is_dir: MagicMock = mock_path_cwd_joinpath_res.is_dir
        mock_path_cwd_joinpath_is_dir.return_value = False

        result = get_apps_dir_path(raise_exc_if_not_exist=False)

        assert result == mock_path_cwd_joinpath_res
        mock_path_cwd.assert_called_once()
        mock_path_cwd_joinpath.assert_called_once_with(SubApp.SUB_APPS_DIR_PATH)
        mock_path_cwd_joinpath_is_dir.assert_called_once()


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
    INCLUDE_ALL_APPS_PATCH_PATH = f"{SERVER_MODULE_PATCH_PATH}.include_all_apps"

    @pytest.mark.parametrize(
        "app_config",
        [
            _build_random_app_config(),
            _build_random_app_config(),  # noqa: PT014
            _build_random_app_config(),  # noqa: PT014
        ],
    )
    @patch(INCLUDE_ALL_ROUTERS_PATCH_PATH)
    @patch(INCLUDE_ALL_APPS_PATCH_PATH)
    def test_build_app_dev_mode(
        self: Self,
        mock_include_all_apps: MagicMock,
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

        mock_include_all_apps.return_value = None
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
        assert mock_include_all_apps.call_args.args == (
            app,
            app_config.mode,
            app_config.apps_to_include,
        )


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


class TestSafeImportModule:
    """Test cases for safe_import_module function."""

    @pytest.mark.parametrize(
        ("name", "package"),
        [
            ("os", None),
            ("pathlib", "pathlib"),
        ],
    )
    def test_safe_import_module_success(self: Self, name: str, package: str) -> None:
        """Test safe_import_module successfully imports module."""
        # Import a standard library module
        module, error = safe_import_module(name, package)

        assert isinstance(module, ModuleType)
        assert error is None
        assert module.__name__ == name

    @pytest.mark.parametrize(
        ("name", "package"),
        [("non_existent_module_12345", None), ("none", "pathlib"), ("", None)],
    )
    def test_safe_import_module_failure(self: Self, name: str, package: str) -> None:
        """Test safe_import_module returns ImportError for non-existent module."""
        error_msg = f"No module named '{name}'" if name else "Module name is empty"

        module, error = safe_import_module(name, package)

        assert module is None
        assert isinstance(error, ImportError)
        assert error_msg == error.msg
        assert name == error.name


class TestSafeGetAttribute:
    """Test cases for safe_get_attribute function."""

    @pytest.mark.parametrize(
        ("obj", "attribute_name"),
        [(str, "isspace"), (int, "from_bytes"), (float, "as_integer_ratio")],
    )
    def test_safe_get_attribute_success(
        self: Self, obj: object, attribute_name: str
    ) -> None:
        """Test safe_get_attribute successfully gets attribute."""
        attribute, error = safe_get_attribute(obj, attribute_name)

        assert attribute == getattr(obj, attribute_name)
        assert callable(attribute)
        assert error is None

    @pytest.mark.parametrize(
        ("obj", "attribute_name"),
        [(str, "non_existent_attribute"), (int, "no"), (float, "none")],
    )
    def test_safe_get_attribute_failure(
        self: Self, obj: object, attribute_name: str
    ) -> None:
        """Test safe_get_attribute returns AttributeError for non-existent attribute."""
        obj_class_name = cast(
            "str",
            obj.__name__ if hasattr(obj, "__name__") else type(obj).__name__,  # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]
        )
        error_msg = f"type object '{obj_class_name}' has no attribute '{attribute_name}'"

        attribute, error = safe_get_attribute(obj, attribute_name)

        assert attribute is None
        assert isinstance(error, AttributeError)
        assert error_msg in str(error)


class TestCheckOrSetAppsImportPath:
    """Test cases for check_or_set_apps_import_path function."""

    SYS_PATH_PATCH_PATH: Final = f"{SERVER_MODULE_PATCH_PATH}.sys"
    GET_APPS_DIR_PATH_PATCH_PATH: Final = f"{SERVER_MODULE_PATCH_PATH}.get_apps_dir_path"

    @patch(GET_APPS_DIR_PATH_PATCH_PATH, spec=get_apps_dir_path)
    @patch(SYS_PATH_PATCH_PATH, spec=sys)
    def test_check_or_set_apps_import_path_adds_path(
        self: Self, mock_sys: MagicMock, mock_get_apps_dir_path: MagicMock
    ) -> None:
        """Test check_or_set_apps_import_path adds path when not present."""
        sys_path = ["/existing/path1", "/existing/path2"]
        apps_path_to_insert = "/test/apps/path"
        mock_apps_path = MagicMock(Path)

        mock_sys.path = sys_path
        mock_get_apps_dir_path.return_value = mock_apps_path

        mock_apps_path_as_posix: MagicMock = mock_apps_path.as_posix
        mock_apps_path_as_posix.return_value = apps_path_to_insert

        check_or_set_apps_import_path()

        assert sys_path[0] == apps_path_to_insert
        mock_get_apps_dir_path.assert_called_once()
        mock_apps_path_as_posix.assert_called_once()

    @patch(GET_APPS_DIR_PATH_PATCH_PATH, spec=get_apps_dir_path)
    @patch(SYS_PATH_PATCH_PATH, spec=sys)
    def test_check_or_set_apps_import_path_path_already_exists(
        self: Self, mock_sys: MagicMock, mock_get_apps_dir_path: MagicMock
    ) -> None:
        """Test check_or_set_apps_import_path when path already exists."""
        sys_path = [SubApp.SUB_APPS_DIR_PATH, "/existing/path1"]
        mock_apps_path = MagicMock(Path)

        mock_sys.path = sys_path
        mock_get_apps_dir_path.return_value = mock_apps_path

        mock_apps_path_as_posix: MagicMock = mock_apps_path.as_posix
        mock_apps_path_as_posix.return_value = SubApp.SUB_APPS_DIR_PATH

        check_or_set_apps_import_path()

        assert sys_path[0] == SubApp.SUB_APPS_DIR_PATH
        mock_get_apps_dir_path.assert_not_called()
        mock_apps_path_as_posix.assert_not_called()


class TestIncludeAllApps:
    """Test cases for include_all_apps function."""

    EXCEPTION_GROUP_MSG: Final = (
        "Failed to include apps to App Hub Backend FastAPI application."
    )
    SAFE_IMPORT_MODULE_PATCH_PATH: Final = (
        f"{SERVER_MODULE_PATCH_PATH}.safe_import_module"
    )
    SAFE_GET_ATTRIBUTE_PATCH_PATH: Final = (
        f"{SERVER_MODULE_PATCH_PATH}.safe_get_attribute"
    )
    CHECK_OR_SET_APPS_IMPORT_PATH_PATCH_PATH: Final = (
        f"{SERVER_MODULE_PATCH_PATH}.check_or_set_apps_import_path"
    )
    GET_SUB_APP_PATH_PREFIX_TO_MOUNT_PATCH_PATH: Final = (
        f"{SERVER_MODULE_PATCH_PATH}.get_sub_app_path_prefix_to_mount"
    )

    @pytest.mark.parametrize(
        ("app_mode", "apps_to_include"),
        [
            (AppMode.TEST, ["test_app"]),
            (AppMode.DEV, ["test_app1", "test_app2"]),
            (AppMode.PROD, ["test_app1", "test_app2", "test_app3"]),
        ],
    )
    @patch(GET_SUB_APP_PATH_PREFIX_TO_MOUNT_PATCH_PATH)
    @patch(CHECK_OR_SET_APPS_IMPORT_PATH_PATCH_PATH)
    @patch(SAFE_IMPORT_MODULE_PATCH_PATH)
    @patch(SAFE_GET_ATTRIBUTE_PATCH_PATH)
    def test_include_all_apps_success(  # noqa: PLR0913
        self: Self,
        mock_safe_get_attribute: MagicMock,
        mock_safe_import_module: MagicMock,
        mock_check_or_set_apps_import_path: MagicMock,
        mock_get_sub_app_path_prefix_to_mount: MagicMock,
        app_mode: AppMode,
        apps_to_include: list[str],
    ) -> None:
        """Test include_all_apps successfully includes apps."""
        sub_app_path_prefix = "/test-app"

        mock_app_module = MagicMock()
        mock_build_sub_app = MagicMock()

        mock_sub_app = MagicMock(spec=FastAPI)
        mock_sub_app_mount: MagicMock = mock_sub_app.mount

        mock_safe_import_module_calls = [
            call(f"src.apps.{app_dir}.{SubApp.APP_MODULE_NAME}")
            for app_dir in apps_to_include
        ]
        mock_safe_get_attribute_calls = [
            call(mock_app_module, SubApp.BUILD_APP_FUNCTION_NAME) for _ in apps_to_include
        ]
        mock_build_sub_app_calls = [call(app_mode) for _ in apps_to_include]
        mock_get_sub_app_path_prefix_to_mount_calls = [
            call(app_dir) for app_dir in apps_to_include
        ]
        mock_sub_app_mount_calls = [
            call(sub_app_path_prefix, mock_sub_app) for _ in apps_to_include
        ]

        mock_check_or_set_apps_import_path.return_value = None
        mock_safe_import_module.return_value = (mock_app_module, None)
        mock_safe_get_attribute.return_value = (mock_build_sub_app, None)
        mock_build_sub_app.return_value = mock_sub_app
        mock_get_sub_app_path_prefix_to_mount.return_value = sub_app_path_prefix
        mock_sub_app_mount.return_value = None

        include_all_apps(mock_sub_app, app_mode, apps_to_include)

        mock_check_or_set_apps_import_path.assert_called_once()
        mock_safe_import_module.assert_has_calls(mock_safe_import_module_calls)
        mock_safe_get_attribute.assert_has_calls(mock_safe_get_attribute_calls)
        assert mock_build_sub_app.call_args_list == mock_build_sub_app_calls
        mock_get_sub_app_path_prefix_to_mount.assert_has_calls(
            mock_get_sub_app_path_prefix_to_mount_calls
        )
        mock_sub_app_mount.assert_has_calls(mock_sub_app_mount_calls)

    @patch(SAFE_IMPORT_MODULE_PATCH_PATH)
    @patch(CHECK_OR_SET_APPS_IMPORT_PATH_PATCH_PATH)
    def test_include_all_apps_import_error(
        self: Self,
        mock_check_or_set_apps_import_path: MagicMock,
        mock_safe_import_module: MagicMock,
    ) -> None:
        """Test include_all_apps handles import errors."""
        import_error = ImportError("Test import error")
        app_dir = "test_app"

        mock_sub_app = MagicMock(spec=FastAPI)
        mock_sub_app_mount: MagicMock = mock_sub_app.mount

        mock_check_or_set_apps_import_path.return_value = None
        mock_safe_import_module.return_value = (None, import_error)

        with pytest.raises(ExceptionGroup, match=self.EXCEPTION_GROUP_MSG) as exc_info:
            include_all_apps(mock_sub_app, AppMode.DEV, [app_dir])

        assert exc_info.value.exceptions == (import_error,)
        mock_check_or_set_apps_import_path.assert_called_once()
        mock_safe_import_module.assert_called_once_with(
            f"src.apps.{app_dir}.{SubApp.APP_MODULE_NAME}",
        )
        mock_sub_app_mount.assert_not_called()

    @patch(SAFE_GET_ATTRIBUTE_PATCH_PATH)
    @patch(SAFE_IMPORT_MODULE_PATCH_PATH)
    @patch(CHECK_OR_SET_APPS_IMPORT_PATH_PATCH_PATH)
    def test_include_all_apps_attribute_error(
        self: Self,
        mock_check_or_set_apps_import_path: MagicMock,
        mock_safe_import_module: MagicMock,
        mock_safe_get_attribute: MagicMock,
    ) -> None:
        """Test include_all_apps handles attribute errors."""
        attribute_error = AttributeError("Function not found")
        app_dir = "test_app"

        mock_app_module = MagicMock()
        mock_sub_app = MagicMock(spec=FastAPI)

        mock_check_or_set_apps_import_path.return_value = None
        mock_safe_import_module.return_value = (mock_app_module, None)
        mock_safe_get_attribute.return_value = (None, attribute_error)

        mock_sub_app_mount: MagicMock = mock_sub_app.mount

        with pytest.raises(ExceptionGroup, match=self.EXCEPTION_GROUP_MSG) as exc_info:
            include_all_apps(mock_sub_app, AppMode.DEV, [app_dir])

        assert exc_info.value.exceptions == (attribute_error,)
        mock_check_or_set_apps_import_path.assert_called_once()
        mock_safe_import_module.assert_called_once_with(
            f"src.apps.{app_dir}.{SubApp.APP_MODULE_NAME}",
        )
        mock_safe_get_attribute.assert_called_once_with(
            mock_app_module, SubApp.BUILD_APP_FUNCTION_NAME
        )
        mock_sub_app_mount.assert_not_called()

    @patch(CHECK_OR_SET_APPS_IMPORT_PATH_PATCH_PATH)
    def test_include_all_apps_empty_list(
        self: Self, mock_check_or_set_apps_import_path: MagicMock
    ) -> None:
        """Test include_all_apps with empty apps list."""
        mock_app = MagicMock(spec=FastAPI)

        # Should not call check_or_set_apps_import_path for empty list
        include_all_apps(mock_app, AppMode.DEV, [])

        mock_check_or_set_apps_import_path.assert_not_called()


class TestGetSubAppPathPrefixToMount:
    """Test cases for get_sub_app_path_prefix_to_mount function."""

    APP_PATH_PREFIX_PATCH_PATH: Final = f"{SERVER_MODULE_PATCH_PATH}.AppPathPrefix"

    @pytest.mark.parametrize(
        ("app_dir", "expected_prefix"),
        [
            ("tic_tac_toe", AppPathPrefix.TIC_TAC_TOE),
            ("TIC_TAC_TOE", AppPathPrefix.TIC_TAC_TOE),
        ],
    )
    def test_get_sub_app_path_prefix_to_mount_valid_app_dir(
        self: Self, app_dir: str, expected_prefix: AppPathPrefix
    ) -> None:
        """
        Test get_sub_app_path_prefix_to_mount with.

        Valid app directory names (case insensitive).
        """
        result = get_sub_app_path_prefix_to_mount(app_dir)
        assert result is expected_prefix

    @pytest.mark.parametrize(
        "invalid_app_dir",
        [
            "nonexistent",
            "invalid_app",
            "unknown",
            "missing",
            "123invalid",
            "",
        ],
    )
    def test_get_sub_app_path_prefix_to_mount_raises_value_error(
        self: Self, invalid_app_dir: str
    ) -> None:
        """
        Test get_sub_app_path_prefix_to_mount raises ValueError.

        For invalid app directories.
        """
        error_msg = (
            f"Path prefix to mount the sub app '{invalid_app_dir}' is not specified."
        )
        error_cause_msg = invalid_app_dir.upper()

        with pytest.raises(ValueError, match=error_msg) as exc_info:
            get_sub_app_path_prefix_to_mount(invalid_app_dir)

        assert isinstance(exc_info.value.__cause__, KeyError)
        assert error_cause_msg in str(exc_info.value.__cause__)
