"""Contains unit tests for App Hub Backend internal/adapters/configs/env.py module."""

from collections.abc import Iterable
from logging import INFO
from pathlib import Path
from typing import Final, Self
from unittest.mock import MagicMock, call, patch

import pytest

from src.internals.adapters.configs.env import (
    EnvConfig,
    build_app_config,
    build_app_contact,
    build_app_license,
    check_apps_errors,
    get_app_mode,
    get_apps_to_include,
    get_cwd_env_file_posix_path,
    get_default_worker_processes,
    get_env_file_path,
    get_worker_processes,
    load_app_config,
    parse_env_apps_dirs_to_include,
    validate_sub_app_package,
    validate_worker_processes,
)
from src.internals.adapters.consts.env import DefaultEnvValue, EnvFileName, EnvVariable
from src.internals.adapters.consts.server import HttpServer, SubApp
from src.internals.core.consts.app import AppMode
from src.internals.core.domains.configs.app import AppConfig, AppContact, AppLicense

ENV_MODULE_PATH: Final = "src.internals.adapters.configs.env"
CPU_COUNT_PATCH_PATH: Final = f"{ENV_MODULE_PATH}.cpu_count"
PATH_PATCH_PATH: Final = f"{ENV_MODULE_PATH}.Path"
CURRENT_WORKING_DIR: Final = Path.cwd()
EMPTY_STR: Final = ""


class TestGetAppMode:
    """Test cases for get_app_mode function."""

    GET_ENV_VALUE_PATCH_PATH: Final = f"{ENV_MODULE_PATH}.get_env_value"

    @patch(GET_ENV_VALUE_PATCH_PATH)
    @pytest.mark.parametrize(
        ("env_value", "expected_app_mode"),
        [
            ("production", AppMode.PROD),
            ("prod", AppMode.PROD),
            ("PRODUCTION", AppMode.PROD),
            ("PROD", AppMode.PROD),
            ("development", AppMode.DEV),
            ("dev", AppMode.DEV),
            ("DEVELOPMENT", AppMode.DEV),
            ("DEV", AppMode.DEV),
            ("test", AppMode.TEST),
            ("TEST", AppMode.TEST),
        ],
    )
    def test_get_app_mode_production(
        self: Self,
        mock_get_env_value: MagicMock,
        env_value: str,
        expected_app_mode: AppMode,
    ) -> None:
        """Test get_app_mode returns PROD for production modes (case insensitive)."""
        mock_get_env_value.return_value = env_value

        assert get_app_mode() == expected_app_mode

        mock_get_env_value.assert_called_once_with(
            EnvVariable.APP_MODE, DefaultEnvValue.APP_MODE
        )

    @patch(GET_ENV_VALUE_PATCH_PATH)
    @pytest.mark.parametrize("unknown_mode", ["test_unknown", "bad_mode", ""])
    def test_get_app_mode_unknown_mode_raises_value_error(
        self: Self, mock_get_env_value: MagicMock, unknown_mode: str
    ) -> None:
        """Test get_app_mode raises ValueError for unknown modes."""
        mock_get_env_value.return_value = unknown_mode

        with pytest.raises(
            ValueError, match=f"Unknown application mode: '{unknown_mode}'."
        ):
            get_app_mode()

        mock_get_env_value.assert_called_once_with(
            EnvVariable.APP_MODE, DefaultEnvValue.APP_MODE
        )

    @patch(GET_ENV_VALUE_PATCH_PATH)
    def test_get_app_mode_uses_default(
        self: Self, mock_get_env_value: MagicMock, /
    ) -> None:
        """Test get_app_mode uses default value when environment variable is not set."""
        mock_get_env_value.return_value = DefaultEnvValue.APP_MODE

        assert get_app_mode() == AppMode.DEV  # Assuming default is development

        mock_get_env_value.assert_called_once_with(
            EnvVariable.APP_MODE, DefaultEnvValue.APP_MODE
        )


class TestGetEnvFilePath:
    """Test cases for get_env_file_path function."""

    @patch(PATH_PATCH_PATH, spec=Path)
    @pytest.mark.parametrize(
        ("app_mode", "expected_env_file"),
        [
            (AppMode.PROD, EnvFileName.PROD),
            (AppMode.DEV, EnvFileName.DEV),
            (AppMode.TEST, EnvFileName.TEST),
        ],
    )
    def test_get_env_file_path_prod(
        self: Self,
        mock_path: MagicMock,
        app_mode: AppMode,
        expected_env_file: EnvFileName,
    ) -> None:
        """Test get_env_file_path for production, development and test modes."""
        expected_path = CURRENT_WORKING_DIR.joinpath(expected_env_file)
        expected_path_posix = expected_path.as_posix()

        mock_cwd_res = MagicMock(Path)
        mock_cwd_func: MagicMock = mock_path.cwd
        mock_cwd_func.return_value = mock_cwd_res

        mock_joinpath_res = MagicMock(Path)
        mock_joinpath_func: MagicMock = mock_cwd_res.joinpath
        mock_joinpath_func.return_value = mock_joinpath_res

        mock_as_posix_func: MagicMock = mock_joinpath_res.as_posix
        mock_as_posix_func.return_value = expected_path_posix

        result = get_env_file_path(app_mode)

        assert result == expected_path_posix

        mock_cwd_func.assert_called_once()
        mock_joinpath_func.assert_called_once_with(expected_env_file)
        mock_as_posix_func.assert_called_once()

    @pytest.mark.parametrize("unknown_mode", ["test_unknown", "bad_mode", ""])
    def test_get_env_file_path_unknown_mode_raises_value_error(
        self: Self, unknown_mode: str
    ) -> None:
        """Test get_env_file_path raises ValueError for unknown application modes."""
        error_msg = f"Unknown application mode: '{unknown_mode}'."

        with pytest.raises(ValueError, match=error_msg):
            get_env_file_path(unknown_mode)  # pyright: ignore[reportArgumentType]


class TestGetCwdEnvFilePosixPath:
    """Test cases for get_cwd_env_file_posix_path function."""

    @patch(PATH_PATCH_PATH, spec=Path)
    @pytest.mark.parametrize(
        "env_file",
        [
            EnvFileName.PROD,
            EnvFileName.DEV,
            EnvFileName.TEST,
        ],
    )
    def test_get_cwd_env_file_posix_path_dev_file(
        self: Self,
        mock_path: MagicMock,
        env_file: EnvFileName,
    ) -> None:
        """Test get_cwd_env_file_posix_path with prod, dev and test environment files."""
        expected_path = CURRENT_WORKING_DIR.joinpath(env_file)
        expected_path_posix = expected_path.as_posix()

        mock_cwd_res = MagicMock(Path)
        mock_cwd_func: MagicMock = mock_path.cwd
        mock_cwd_func.return_value = mock_cwd_res

        mock_joinpath_res = MagicMock(Path)
        mock_joinpath_func: MagicMock = mock_cwd_res.joinpath
        mock_joinpath_func.return_value = mock_joinpath_res

        mock_as_posix_func: MagicMock = mock_joinpath_res.as_posix
        mock_as_posix_func.return_value = expected_path_posix

        result = get_cwd_env_file_posix_path(env_file)

        assert result == expected_path_posix

        mock_cwd_func.assert_called_once()
        mock_joinpath_func.assert_called_once_with(env_file)
        mock_as_posix_func.assert_called_once()


class TestBuildAppContact:
    """Test cases for build_app_contact function."""

    NAME: Final = "John Doe"
    URL: Final = "https://example.com"
    EMAIL: Final = "john@example.com"

    def test_build_app_contact_with_all_fields(self: Self, /) -> None:
        """Test build_app_contact with all fields provided."""
        env_config: EnvConfig = {
            EnvVariable.APP_CONTACT_NAME: self.NAME,
            EnvVariable.APP_CONTACT_URL: self.URL,
            EnvVariable.APP_CONTACT_EMAIL: self.EMAIL,
        }

        contact = build_app_contact(env_config)

        assert isinstance(contact, AppContact)
        assert contact.name == self.NAME
        assert contact.url == self.URL
        assert contact.email == self.EMAIL

    def test_build_app_contact_with_defaults(self: Self, /) -> None:
        """Test build_app_contact with default values."""
        env_config: EnvConfig = {}

        contact = build_app_contact(env_config)

        assert isinstance(contact, AppContact)
        assert contact.name == EMPTY_STR
        assert contact.url == EMPTY_STR
        assert contact.email == EMPTY_STR

    def test_build_app_contact_mixed_fields(self: Self, /) -> None:
        """Test build_app_contact with some fields provided."""
        env_config: EnvConfig = {
            EnvVariable.APP_CONTACT_NAME: self.NAME,
            EnvVariable.APP_CONTACT_EMAIL: self.EMAIL,
            # URL not provided
        }

        contact = build_app_contact(env_config)

        assert isinstance(contact, AppContact)
        assert contact.name == self.NAME
        assert contact.url == EMPTY_STR
        assert contact.email == self.EMAIL


class TestBuildAppLicense:
    """Test cases for build_app_license function."""

    NAME: Final = "MIT License"
    URL: Final = "https://opensource.org/licenses/MIT"

    def test_build_app_license_with_all_fields(self: Self, /) -> None:
        """Test build_app_license with all fields provided."""
        env_config: EnvConfig = {
            EnvVariable.APP_LICENSE_NAME: self.NAME,
            EnvVariable.APP_LICENSE_URL: self.URL,
        }

        license_info = build_app_license(env_config)

        assert isinstance(license_info, AppLicense)
        assert license_info.name == self.NAME
        assert license_info.url == self.URL

    def test_build_app_license_with_defaults(self: Self, /) -> None:
        """Test build_app_license with default values."""
        env_config: EnvConfig = {}

        license_info = build_app_license(env_config)

        assert isinstance(license_info, AppLicense)
        assert license_info.name == EMPTY_STR
        assert license_info.url == EMPTY_STR

    def test_build_app_license_mixed_fields(self: Self, /) -> None:
        """Test build_app_license with some fields provided."""
        env_config: EnvConfig = {
            EnvVariable.APP_LICENSE_NAME: self.NAME
            # URL not provided
        }

        license_info = build_app_license(env_config)

        assert isinstance(license_info, AppLicense)
        assert license_info.name == self.NAME
        assert license_info.url == EMPTY_STR


class TestValidateWorkerProcesses:
    """Test cases for validate_worker_processes function."""

    @pytest.mark.parametrize(
        "worker_processes",
        [
            0,
            1,
            4,
            100,
        ],
    )
    def test_validate_worker_processes_positive(
        self: Self, worker_processes: int
    ) -> None:
        """Test validate_worker_processes with non-negative values."""
        # Should not raise any exception
        validate_worker_processes(worker_processes)

    @pytest.mark.parametrize(
        "negative_worker_processes",
        [
            -1,
            -100,
        ],
    )
    def test_validate_worker_processes_negative_raises_value_error(
        self: Self, negative_worker_processes: int
    ) -> None:
        """Test validate_worker_processes raises ValueError for negative values."""
        error_msg = (
            "The number of worker processes must be "
            f"a non-negative integer, got: '{negative_worker_processes}'."
        )

        with pytest.raises(ValueError, match=error_msg):
            validate_worker_processes(negative_worker_processes)


class TestGetDefaultWorkerProcesses:
    """Test cases for get_default_worker_processes function."""

    @patch(CPU_COUNT_PATCH_PATH)
    @pytest.mark.parametrize("logical_cpu_count", [1, 2, 4, 100])
    def test_get_default_worker_processes_with_cpu_count(
        self: Self, mock_cpu_count: MagicMock, logical_cpu_count: int
    ) -> None:
        """Test get_default_worker_processes with valid CPU count."""
        expected = max(HttpServer.MIN_WORKER_PROCESSES, logical_cpu_count)

        mock_cpu_count.return_value = logical_cpu_count

        result = get_default_worker_processes()

        assert result == expected

    @patch(CPU_COUNT_PATCH_PATH)
    def test_get_default_worker_processes_no_cpu_count(
        self: Self, mock_cpu_count: MagicMock, /
    ) -> None:
        """Test get_default_worker_processes when cpu_count returns None."""
        mock_cpu_count.return_value = None

        result = get_default_worker_processes()

        assert result == HttpServer.MIN_WORKER_PROCESSES

    @patch(CPU_COUNT_PATCH_PATH)
    @pytest.mark.parametrize("negative_logical_cpu_count", [-1, -100])
    def test_get_default_worker_processes_negative_cpu_count(
        self: Self, mock_cpu_count: MagicMock, negative_logical_cpu_count: int
    ) -> None:
        """Test get_default_worker_processes with negative logical CPU count."""
        mock_cpu_count.return_value = negative_logical_cpu_count

        result = get_default_worker_processes()

        assert result == HttpServer.MIN_WORKER_PROCESSES


class TestGetWorkerProcesses:
    """Test cases for get_worker_processes function."""

    @pytest.mark.parametrize(
        "env_worker_processes",
        [
            "1",
            "4",
            "100",
        ],
    )
    def test_get_worker_processes_positive_integer(
        self: Self, /, env_worker_processes: str
    ) -> None:
        """Test get_worker_processes with positive integer string."""
        result = get_worker_processes(env_worker_processes)
        assert result == int(env_worker_processes)

    @patch(CPU_COUNT_PATCH_PATH)
    def test_get_worker_processes_zero(self: Self, mock_cpu_count: MagicMock, /) -> None:
        """Test get_worker_processes with zero string."""
        logical_cpu_count = 2
        mock_cpu_count.return_value = logical_cpu_count

        result = get_worker_processes("0")

        assert result == logical_cpu_count

    @pytest.mark.parametrize("negative_env_worker_processes", ["-1", "-100"])
    def test_get_worker_processes_negative_integer_raises_value_error(
        self: Self, /, negative_env_worker_processes: str
    ) -> None:
        """Test get_worker_processes raises ValueError for negative integers."""
        error_msg = (
            f"Invalid number of worker processes: '{negative_env_worker_processes}'. "
            "It must be a non-negative integer."
        )
        error_cause_msg = (
            "The number of worker processes must be a "
            f"non-negative integer, got: '{negative_env_worker_processes}'."
        )

        with pytest.raises(
            ValueError,
            match=error_msg,
        ) as exc_info:
            get_worker_processes(negative_env_worker_processes)

        assert isinstance(exc_info.value.__cause__, ValueError)
        assert str(exc_info.value.__cause__) == error_cause_msg

    @pytest.mark.parametrize(
        "invalid_env_worker_processes",
        [
            "abc",
            "1.5",
            "3.14",
            "",
            " ",
            "not_a_number",
        ],
    )
    def test_get_worker_processes_invalid_string_raises_value_error(
        self: Self, /, invalid_env_worker_processes: str
    ) -> None:
        """Test get_worker_processes raises ValueError for invalid strings."""
        error_msg = (
            f"Invalid number of worker processes: '{invalid_env_worker_processes}'. "
            "It must be a non-negative integer."
        )
        error_cause_msg = (
            f"invalid literal for int() with base 10: '{invalid_env_worker_processes}'"
        )

        with pytest.raises(ValueError, match=error_msg) as exc_info:
            get_worker_processes(invalid_env_worker_processes)

        assert isinstance(exc_info.value.__cause__, ValueError)
        assert str(exc_info.value.__cause__) == error_cause_msg


class TestGetAppsToInclude:
    """Test cases for get_apps_to_include function."""

    SUB_APPS_DIR_PATH: Final = Path("tests/sub_apps")
    GET_APPS_DIR_PATH_PATCH_PATH: Final = f"{ENV_MODULE_PATH}.get_apps_dir_path"
    VALIDATE_SUB_APP_PACKAGE_PATCH_PATH: Final = (
        f"{ENV_MODULE_PATH}.validate_sub_app_package"
    )

    @pytest.mark.parametrize("empty_env_app_dirs", ["", "   ,", "  ", " , ", ", , "])
    def test_get_apps_to_include_empty_string(
        self: Self, empty_env_app_dirs: str
    ) -> None:
        """Test get_apps_to_include with empty string, whitespace, or commas."""
        # Should trim whitespace and commas
        result = get_apps_to_include(empty_env_app_dirs)
        assert result == []

    @patch(GET_APPS_DIR_PATH_PATCH_PATH)
    @patch(VALIDATE_SUB_APP_PACKAGE_PATCH_PATH)
    @pytest.mark.parametrize(
        "env_app_dirs",
        [
            "test_sub_app_1",
            "test_sub_app_1,test_sub_app_2",
            "test_sub_app_1,test_sub_app_2,test_sub_app_3",
        ],
    )
    def test_get_apps_to_include_single_app(
        self: Self,
        mock_validate_sub_app_package: MagicMock,
        mock_get_apps_dir_path: MagicMock,
        env_app_dirs: str,
    ) -> None:
        """Test get_apps_to_include with single and multiple apps."""
        expected_result = env_app_dirs.split(",")

        mock_get_apps_dir_path.return_value = self.SUB_APPS_DIR_PATH
        mock_validate_sub_app_package.return_value = None
        check_apps_dirs_calls = [
            call(self.SUB_APPS_DIR_PATH, app_dir) for app_dir in expected_result
        ]

        result = get_apps_to_include(env_app_dirs)

        assert result == expected_result
        mock_get_apps_dir_path.assert_called_once_with(raise_exc_if_not_exist=False)
        mock_validate_sub_app_package.assert_has_calls(check_apps_dirs_calls)

    @patch(GET_APPS_DIR_PATH_PATCH_PATH)
    @patch(VALIDATE_SUB_APP_PACKAGE_PATCH_PATH)
    @pytest.mark.parametrize(
        ("env_app_dirs", "expected_result"),
        [
            ("app1 , app2", ["app1", "app2"]),
            ("app1 ,,, app2", ["app1", "app2"]),
            ("app1 , app2 , app3", ["app1", "app2", "app3"]),
        ],
    )
    def test_get_apps_to_include_trimmed_input(
        self: Self,
        mock_validate_sub_app_package: MagicMock,
        mock_get_apps_dir_path: MagicMock,
        env_app_dirs: str,
        expected_result: list[str],
    ) -> None:
        """Test get_apps_to_include trims whitespace and commas."""
        mock_get_apps_dir_path.return_value = self.SUB_APPS_DIR_PATH
        mock_validate_sub_app_package.return_value = None
        check_apps_dirs_calls = [
            call(self.SUB_APPS_DIR_PATH, app_dir) for app_dir in expected_result
        ]

        result = get_apps_to_include(env_app_dirs)

        assert result == expected_result
        mock_get_apps_dir_path.assert_called_once_with(raise_exc_if_not_exist=False)
        mock_validate_sub_app_package.assert_has_calls(check_apps_dirs_calls)

    @patch(GET_APPS_DIR_PATH_PATCH_PATH)
    @patch(VALIDATE_SUB_APP_PACKAGE_PATCH_PATH)
    def test_get_apps_to_include_with_errors_raises_exception_group(
        self: Self,
        mock_validate_sub_app_package: MagicMock,
        mock_get_apps_dir_path: MagicMock,
        /,
    ) -> None:
        """Test get_apps_to_include raises ExceptionGroup when errors occur."""
        error = FileNotFoundError("App1 not found")
        error_msg = (
            "The apps listed in the environment file under the variable: "
            f"'{EnvVariable.APPS_TO_INCLUDE}' either do not exist "
            "or are not valid packages."
        )

        mock_get_apps_dir_path.return_value = self.SUB_APPS_DIR_PATH
        mock_validate_sub_app_package.return_value = error

        with pytest.raises(ExceptionGroup, match=error_msg) as exc_info:
            get_apps_to_include("app1")

        assert exc_info.value.exceptions == (error,)


class TestValidateSubAppPackage:
    """Test cases for validate_sub_app_package function."""

    APP_DIR: Final = "test_sub_app"

    def test_validate_sub_app_package_valid_app(self: Self, /) -> None:
        """Test validate_sub_app_package with valid app directory."""
        app_module = f"{SubApp.APP_MODULE_NAME}.py"

        mock_apps_path = MagicMock(Path)
        mock_app_dir_path = MagicMock(Path)
        mock_app_module_path = MagicMock(Path)

        mock_apps_path_joinpath: MagicMock = mock_apps_path.joinpath
        mock_apps_path_joinpath.return_value = mock_app_dir_path
        mock_app_dir_path_is_dir: MagicMock = mock_app_dir_path.is_dir
        mock_app_dir_path_is_dir.return_value = True

        mock_app_dir_path_joinpath: MagicMock = mock_app_dir_path.joinpath
        mock_app_dir_path_joinpath.return_value = mock_app_module_path
        mock_app_module_path_is_file: MagicMock = mock_app_module_path.is_file
        mock_app_module_path_is_file.return_value = True

        result = validate_sub_app_package(mock_apps_path, self.APP_DIR)

        assert result is None
        mock_apps_path_joinpath.assert_called_once_with(self.APP_DIR)
        mock_app_dir_path_is_dir.assert_called_once()
        mock_app_dir_path_joinpath.assert_called_once_with(app_module)
        mock_app_module_path_is_file.assert_called_once()

    def test_validate_sub_app_package_missing_directory(self: Self, /) -> None:
        """Test validate_sub_app_package with missing directory."""
        error_msg = f"The '{self.APP_DIR}' app directory is missing at: '{self.APP_DIR}'."

        mock_apps_path = MagicMock(Path)
        mock_app_dir_path = MagicMock(Path)

        mock_apps_path_joinpath: MagicMock = mock_apps_path.joinpath
        mock_apps_path_joinpath.return_value = mock_app_dir_path
        mock_app_dir_path_is_dir: MagicMock = mock_app_dir_path.is_dir
        mock_app_dir_path_is_dir.return_value = False
        mock_apps_path_as_posix: MagicMock = mock_apps_path.as_posix
        mock_apps_path_as_posix.return_value = self.APP_DIR

        result = validate_sub_app_package(mock_apps_path, self.APP_DIR)

        assert isinstance(result, FileNotFoundError)
        assert error_msg in str(result)
        mock_apps_path_joinpath.assert_called_once_with(self.APP_DIR)
        mock_app_dir_path_is_dir.assert_called_once()
        mock_apps_path_as_posix.assert_called_once()

    def test_validate_sub_app_package_missing_app_py(self: Self, /) -> None:
        """Test validate_sub_app_package with missing app.py file."""
        app_module = f"{SubApp.APP_MODULE_NAME}.py"
        error_msg = f"The '{self.APP_DIR}' app directory is missing '{app_module}' file."

        mock_apps_path = MagicMock(Path)
        mock_app_dir_path = MagicMock(Path)
        mock_app_module_path = MagicMock(Path)

        mock_apps_path_joinpath: MagicMock = mock_apps_path.joinpath
        mock_apps_path_joinpath.return_value = mock_app_dir_path
        mock_app_dir_path_is_dir: MagicMock = mock_app_dir_path.is_dir
        mock_app_dir_path_is_dir.return_value = True
        mock_app_dir_path_joinpath: MagicMock = mock_app_dir_path.joinpath
        mock_app_dir_path_joinpath.return_value = mock_app_module_path

        mock_app_module_path_is_file: MagicMock = mock_app_module_path.is_file
        mock_app_module_path_is_file.return_value = False

        result = validate_sub_app_package(mock_apps_path, self.APP_DIR)

        assert isinstance(result, FileNotFoundError)
        assert error_msg in str(result)
        mock_apps_path_joinpath.assert_called_once_with(self.APP_DIR)
        mock_app_dir_path_is_dir.assert_called_once()
        mock_app_dir_path_joinpath.assert_called_once_with(app_module)
        mock_app_module_path_is_file.assert_called_once()


class TestCheckAppsErrors:
    """Test cases for check_apps_errors function."""

    @pytest.mark.parametrize("empty_errors", [[], [None, None], (None, None)])
    def test_check_apps_errors_empty_iterable(
        self: Self, empty_errors: Iterable[None]
    ) -> None:
        """Test check_apps_errors with empty iterable."""
        # Should not raise any exception
        check_apps_errors(empty_errors)

    def test_check_apps_errors_with_file_not_found_errors(self: Self, /) -> None:
        """Test check_apps_errors with FileNotFoundError instances."""
        first_error = FileNotFoundError("Error 1")
        second_error = FileNotFoundError("Error 2")
        errors = (None, first_error, None, second_error, None)
        expected_errors = tuple(err for err in errors if err)
        error_msg = (
            "The apps listed in the environment file under the variable: "
            f"'{EnvVariable.APPS_TO_INCLUDE}' either do not exist "
            "or are not valid packages."
        )

        with pytest.raises(ExceptionGroup, match=error_msg) as exc_info:
            check_apps_errors(errors)

        assert exc_info.value.exceptions == expected_errors


class TestLoadAppConfig:
    """Test cases for load_app_config function."""

    @patch(f"{ENV_MODULE_PATH}.build_app_config")
    @patch(f"{ENV_MODULE_PATH}.get_env_config")
    @patch(f"{ENV_MODULE_PATH}.get_env_file_path")
    def test_load_app_config_execution(
        self: Self,
        mock_get_env_file_path: MagicMock,
        mock_get_env_config: MagicMock,
        mock_build_app_config: MagicMock,
    ) -> None:
        """Test load_app_config execution."""
        # Should not raise any exception
        app_mode = AppMode.TEST
        env_file_path = "/path/to/.env"
        env_config: EnvConfig = {}
        app_config = AppConfig(
            path_prefix="/api",
            version="1.2.3",
            host="localhost",
            apps_to_include=[],
            port=8080,
            mode=app_mode,
            title="App Hub Backend",
            summary="App Hub Backend is a FastAPI application",
            description="App Hub Backend is a FastAPI application",
            contact=AppContact(
                name="John Doe",
                url="https://example.com",
                email="gB1wF@gmail.com",
            ),
            license=AppLicense(
                name="MIT License",
                url="https://opensource.org/licenses/MIT",
            ),
            openapi_url="/openapi.json",
            swagger_ui_url="/docs",
            redoc_url="/redoc",
            log_level=20,
            worker_processes=1,
            max_concurrent_connections=100,
            recycle_worker_after_requests=100,
        )

        mock_get_env_file_path.return_value = env_file_path
        mock_get_env_config.return_value = env_config
        mock_build_app_config.return_value = app_config

        result = load_app_config(app_mode)

        assert result == app_config
        mock_get_env_file_path.assert_called_once_with(app_mode)
        mock_get_env_config.assert_called_once_with(env_file_path, verbose=True)
        mock_build_app_config.assert_called_once_with(app_mode, env_config)


class TestParseEnvAppsDirsToInclude:
    """Test cases for parse_env_apps_dirs_to_include function."""

    @pytest.mark.parametrize("env_app_dirs", ["", "  ", ",,, , ,,", " ,", ", ,"])
    def test_parse_env_apps_dirs_to_include_without_apps(
        self: Self, env_app_dirs: str
    ) -> None:
        """Test parse_env_apps_dirs_to_include without apps."""
        result = parse_env_apps_dirs_to_include(env_app_dirs)
        assert result == []

    @pytest.mark.parametrize(
        ("env_app_dirs", "expected_apps"),
        [
            ("app1", ["app1"]),
            ("app1,app2", ["app1", "app2"]),
            ("app1,app2,app3", ["app1", "app2", "app3"]),
            ("app1 , app2 , app3", ["app1", "app2", "app3"]),
            (",app1,app2,app3,", ["app1", "app2", "app3"]),
            ("app1,,,app2,,app3", ["app1", "app2", "app3"]),
            (" , app1 , , app2 , , , app3 , ", ["app1", "app2", "app3"]),
            (
                "app-v1,app_test,app.test,app@123",
                ["app-v1", "app_test", "app.test", "app@123"],
            ),
            ("app1,   ,app2,	,app3", ["app1", "app2", "app3"]),
        ],
    )
    def test_parse_env_apps_dirs_to_include_with_apps(
        self: Self, env_app_dirs: str, expected_apps: list[str]
    ) -> None:
        """Test parse_env_apps_dirs_to_include with apps."""
        result = parse_env_apps_dirs_to_include(env_app_dirs)
        assert result == expected_apps


class TestBuildAppConfig:
    """Test cases for build_app_config function."""

    ENV_CONFIG: Final[EnvConfig] = {
        EnvVariable.LOG_LEVEL: "INFO",
        EnvVariable.APP_PORT: "8000",
        EnvVariable.APP_WORKER_PROCESSES: "4",
        EnvVariable.APP_RECYCLE_WORKER_AFTER_REQUESTS: "100",
        EnvVariable.APP_MAX_CONCURRENT_CONNECTIONS: "100",
        EnvVariable.APPS_TO_INCLUDE: "app1,app2",
        EnvVariable.APP_PATH_PREFIX: "/api",
        EnvVariable.APP_VERSION: "1.0.0",
        EnvVariable.APP_HOST: "localhost",
        EnvVariable.APP_TITLE: "App Hub",
        EnvVariable.APP_SUMMARY: "App Hub Summary",
        EnvVariable.APP_DESCRIPTION: "App Hub Description",
        EnvVariable.OPENAPI_JSON_PATH: "/openapi.json",
        EnvVariable.SWAGGER_UI_PATH: "/docs",
        EnvVariable.REDOC_PATH: "/redoc",
        EnvVariable.APP_CONTACT_NAME: "John Doe",
        EnvVariable.APP_CONTACT_URL: "https://example.com",
        EnvVariable.APP_CONTACT_EMAIL: "john.doe@example.com",
        EnvVariable.APP_LICENSE_NAME: "MIT License",
        EnvVariable.APP_LICENSE_URL: "https://opensource.org/licenses/MIT",
    }

    @pytest.mark.parametrize(
        ("env_config", "expected_app_config"),
        [
            (
                ENV_CONFIG,
                AppConfig(
                    recycle_worker_after_requests=int(
                        ENV_CONFIG[EnvVariable.APP_RECYCLE_WORKER_AFTER_REQUESTS]
                    ),
                    max_concurrent_connections=int(
                        ENV_CONFIG[EnvVariable.APP_MAX_CONCURRENT_CONNECTIONS]
                    ),
                    apps_to_include=ENV_CONFIG[EnvVariable.APPS_TO_INCLUDE].split(","),
                    worker_processes=int(ENV_CONFIG[EnvVariable.APP_WORKER_PROCESSES]),
                    path_prefix=ENV_CONFIG[EnvVariable.APP_PATH_PREFIX],
                    version=ENV_CONFIG[EnvVariable.APP_VERSION],
                    host=ENV_CONFIG[EnvVariable.APP_HOST],
                    port=int(ENV_CONFIG[EnvVariable.APP_PORT]),
                    title=ENV_CONFIG[EnvVariable.APP_TITLE],
                    summary=ENV_CONFIG[EnvVariable.APP_SUMMARY],
                    description=ENV_CONFIG[EnvVariable.APP_DESCRIPTION],
                    openapi_url=ENV_CONFIG[EnvVariable.OPENAPI_JSON_PATH],
                    swagger_ui_url=ENV_CONFIG[EnvVariable.SWAGGER_UI_PATH],
                    redoc_url=ENV_CONFIG[EnvVariable.REDOC_PATH],
                    log_level=INFO,
                    mode=AppMode.DEV,
                    contact=AppContact(
                        name=ENV_CONFIG[EnvVariable.APP_CONTACT_NAME],
                        url=ENV_CONFIG[EnvVariable.APP_CONTACT_URL],
                        email=ENV_CONFIG[EnvVariable.APP_CONTACT_EMAIL],
                    ),
                    license=AppLicense(
                        name=ENV_CONFIG[EnvVariable.APP_LICENSE_NAME],
                        url=ENV_CONFIG[EnvVariable.APP_LICENSE_URL],
                    ),
                ),
            ),
            (
                {},
                AppConfig(
                    path_prefix=DefaultEnvValue.APP_PATH_PREFIX,
                    version=DefaultEnvValue.APP_VERSION,
                    host=DefaultEnvValue.APP_HOST,
                    port=int(DefaultEnvValue.APP_PORT),
                    mode=AppMode.DEV,  # Assuming default mode is DEV
                    title=DefaultEnvValue.APP_TITLE,
                    summary=DefaultEnvValue.APP_SUMMARY,
                    description=DefaultEnvValue.APP_DESCRIPTION,
                    openapi_url=DefaultEnvValue.OPENAPI_JSON_PATH,
                    swagger_ui_url=DefaultEnvValue.SWAGGER_UI_PATH,
                    redoc_url=DefaultEnvValue.REDOC_PATH,
                    contact=AppContact("", "", ""),
                    license=AppLicense("", ""),
                    log_level=INFO,
                    worker_processes=int(DefaultEnvValue.APP_WORKER_PROCESSES),
                    max_concurrent_connections=int(
                        DefaultEnvValue.APP_MAX_CONCURRENT_CONNECTIONS
                    ),
                    recycle_worker_after_requests=int(
                        DefaultEnvValue.APP_MAX_CONCURRENT_CONNECTIONS
                    ),
                    apps_to_include=[],  # Assuming empty list for apps to include
                ),
            ),
        ],
    )
    @patch(f"{ENV_MODULE_PATH}.map_to_port")
    @patch(f"{ENV_MODULE_PATH}.map_to_log_level")
    @patch(f"{ENV_MODULE_PATH}.map_to_positive_int")
    @patch(f"{ENV_MODULE_PATH}.get_apps_to_include")
    @patch(f"{ENV_MODULE_PATH}.build_app_contact")
    @patch(f"{ENV_MODULE_PATH}.build_app_license")
    @patch(f"{ENV_MODULE_PATH}.get_worker_processes")
    def test_build_app_config_calls_all_dependencies(  # noqa: PLR0913
        self: Self,
        mock_get_worker_processes: MagicMock,
        mock_build_app_license: MagicMock,
        mock_build_app_contact: MagicMock,
        mock_get_apps_to_include: MagicMock,
        mock_map_to_positive_int: MagicMock,
        mock_map_to_log_level: MagicMock,
        mock_map_to_port: MagicMock,
        env_config: EnvConfig,
        expected_app_config: AppConfig,
    ) -> None:
        """
        Test that build_app_config.

        Correctly calls all required dependencies.
        Uses default values when the environment configuration is empty.
        """
        mock_map_to_port.return_value = expected_app_config.port
        mock_get_apps_to_include.return_value = expected_app_config.apps_to_include
        mock_build_app_contact.return_value = expected_app_config.contact
        mock_build_app_license.return_value = expected_app_config.license
        mock_map_to_log_level.return_value = expected_app_config.log_level
        mock_get_worker_processes.return_value = expected_app_config.worker_processes
        mock_map_to_positive_int.return_value = (
            expected_app_config.max_concurrent_connections
        )
        map_to_positive_int_calls = [
            call(
                env_config.get(
                    EnvVariable.APP_MAX_CONCURRENT_CONNECTIONS,
                    DefaultEnvValue.APP_MAX_CONCURRENT_CONNECTIONS,
                )
            ),
            call(
                env_config.get(
                    EnvVariable.APP_RECYCLE_WORKER_AFTER_REQUESTS,
                    DefaultEnvValue.APP_RECYCLE_WORKER_AFTER_REQUESTS,
                )
            ),
        ]

        result = build_app_config(expected_app_config.mode, env_config)

        # Verify all functions are called
        assert result == expected_app_config
        mock_map_to_port.assert_called_once_with(
            env_config.get(EnvVariable.APP_PORT, DefaultEnvValue.APP_PORT)
        )
        mock_get_apps_to_include.assert_called_once_with(
            env_config.get(EnvVariable.APPS_TO_INCLUDE, DefaultEnvValue.APPS_TO_INCLUDE)
        )
        mock_build_app_contact.assert_called_once_with(env_config)
        mock_build_app_license.assert_called_once_with(env_config)
        mock_map_to_log_level.assert_called_once_with(
            env_config.get(EnvVariable.LOG_LEVEL, DefaultEnvValue.LOG_LEVEL)
        )
        mock_get_worker_processes.assert_called_once_with(
            env_config.get(
                EnvVariable.APP_WORKER_PROCESSES, DefaultEnvValue.APP_WORKER_PROCESSES
            )
        )
        mock_map_to_positive_int.assert_has_calls(map_to_positive_int_calls)
