"""Logic for loading app configuration from environment files and variables."""

from collections.abc import Sequence
from os import cpu_count
from os import getenv as get_env_value
from pathlib import Path
from typing import cast

from dotenv import dotenv_values as get_env_config
from tic_tac_toe.internals.adapters.configs.log import map_to_log_level
from tic_tac_toe.internals.adapters.configs.server import map_to_port
from tic_tac_toe.internals.adapters.consts.env import (
    DefaultEnvValue,
    EnvFileName,
    EnvVariable,
)
from tic_tac_toe.internals.adapters.consts.server import App, HttpServer
from tic_tac_toe.internals.core.consts.app import AppMode
from tic_tac_toe.internals.core.domains.configs.app import (
    AppConfig,
    AppContact,
    AppLicense,
)
from tic_tac_toe.internals.utils.mapper import map_to_positive_int

type EnvConfig = dict[str, str]


def get_app_mode() -> AppMode:
    """
    Get application mode.

    Returns:
        AppMode: Application mode.
    """
    app_mode = get_env_value(EnvVariable.APP_MODE, DefaultEnvValue.APP_MODE)

    match app_mode.lower():
        case "prod" | "production":
            return AppMode.PROD
        case "dev" | "development":
            return AppMode.DEV
        case "test":
            return AppMode.TEST
        case _:
            msg = f"Unknown application mode: '{app_mode}'."
            raise ValueError(msg)


def load_app_config(app_mode: AppMode, /) -> AppConfig:
    """
    Load application configuration.

    Args:
        app_mode (AppMode): Application mode.

    Returns:
        AppConfig: Application configuration.
    """
    env_file_path = get_env_file_path(app_mode)
    env_config = cast("EnvConfig", get_env_config(env_file_path, verbose=True))

    return build_app_config(app_mode, env_config)


def build_app_config(app_mode: AppMode, env_config: EnvConfig, /) -> AppConfig:
    """
    Build application configuration.

    Args:
        app_mode (AppMode): Application mode.
        env_config (dict): Environment configuration.

    Returns:
        AppConfig: Application configuration.
    """
    env_log_level: str = env_config.get(EnvVariable.LOG_LEVEL, DefaultEnvValue.LOG_LEVEL)
    env_port: str = env_config.get(EnvVariable.APP_PORT, DefaultEnvValue.APP_PORT)
    env_worker_processes: str = env_config.get(
        EnvVariable.APP_WORKER_PROCESSES, DefaultEnvValue.APP_WORKER_PROCESSES
    )
    env_recycle_worker_after_requests: str = env_config.get(
        EnvVariable.APP_RECYCLE_WORKER_AFTER_REQUESTS,
        DefaultEnvValue.APP_RECYCLE_WORKER_AFTER_REQUESTS,
    )
    env_max_concurrent_connections: str = env_config.get(
        EnvVariable.APP_MAX_CONCURRENT_CONNECTIONS,
        DefaultEnvValue.APP_MAX_CONCURRENT_CONNECTIONS,
    )

    return AppConfig(
        mode=app_mode,
        path_prefix=env_config.get(
            EnvVariable.APP_PATH_PREFIX, DefaultEnvValue.APP_PATH_PREFIX
        ),
        version=env_config.get(EnvVariable.APP_VERSION, DefaultEnvValue.APP_VERSION),
        host=env_config.get(EnvVariable.APP_HOST, DefaultEnvValue.APP_HOST),
        title=env_config.get(EnvVariable.APP_TITLE, DefaultEnvValue.APP_TITLE),
        summary=env_config.get(EnvVariable.APP_SUMMARY, DefaultEnvValue.APP_SUMMARY),
        description=env_config.get(
            EnvVariable.APP_DESCRIPTION, DefaultEnvValue.APP_DESCRIPTION
        ),
        openapi_url=env_config.get(
            EnvVariable.OPENAPI_JSON_PATH, DefaultEnvValue.OPENAPI_JSON_PATH
        ),
        swagger_ui_url=env_config.get(
            EnvVariable.SWAGGER_UI_PATH, DefaultEnvValue.SWAGGER_UI_PATH
        ),
        redoc_url=env_config.get(EnvVariable.REDOC_PATH, DefaultEnvValue.REDOC_PATH),
        port=map_to_port(env_port),
        contact=build_app_contact(env_config),
        license=build_app_license(env_config),
        log_level=map_to_log_level(env_log_level),
        worker_processes=get_worker_processes(env_worker_processes),
        max_concurrent_connections=map_to_positive_int(env_max_concurrent_connections),
        recycle_worker_after_requests=map_to_positive_int(
            env_recycle_worker_after_requests
        ),
    )


def get_env_file_path(app_mode: AppMode, /) -> str:
    """
    Get .env file path by application mode.

    Args:
        app_mode (AppMode): Application mode.

    Raises:
        ValueError: If application mode is unknown.

    Returns:
        str: .env file path.
    """
    match app_mode:
        case AppMode.PROD:
            return get_cwd_env_file_posix_path(EnvFileName.PROD)
        case AppMode.DEV:
            return get_cwd_env_file_posix_path(EnvFileName.DEV)
        case AppMode.TEST:
            return get_cwd_env_file_posix_path(EnvFileName.TEST)
        case _:
            msg = f"Unknown application mode: '{app_mode}'."
            raise ValueError(msg)


def get_cwd_env_file_posix_path(env_file: EnvFileName, /) -> str:
    """
    Retrieve the path to the .env file located in the app working directory.

    Args:
        env_file (EnvFileName): The name of the environment file.

    Returns:
        str: The .env file path in Posix format.
    """
    current_file_path = Path(__file__)

    app_path_parts = trim_path_parts_to_app_dir(current_file_path.parts, App.APP_DIR)
    app_dir_path = Path(*app_path_parts)

    env_file_path = app_dir_path.joinpath(env_file)
    return env_file_path.as_posix()


def trim_path_parts_to_app_dir(
    file_path_parts: Sequence[str], app_dir: str
) -> tuple[str, ...]:
    """
    Trim path parts to app directory.

    Args:
        file_path_parts (Sequence[str]): Path parts (ex: ['path', 'to', 'file']).
        app_dir (str): Application directory.

    Raises:
        FileNotFoundError: If app directory is missing.

    Returns:
        tuple[str, ...]: Trimmed path parts.
    """
    try:
        file_path_parts_end_to_start = file_path_parts[::-1]
        app_dir_index = file_path_parts_end_to_start.index(app_dir)
        app_path_parts_end_to_start = file_path_parts_end_to_start[app_dir_index:]
        app_path_parts = tuple(app_path_parts_end_to_start[::-1])
    except ValueError as error:
        msg = f"The '{app_dir}' application project directory is missing."
        raise FileNotFoundError(msg) from error
    else:
        return app_path_parts


def build_app_contact(env_config: EnvConfig, /) -> AppContact:
    """
    Build application contact information.

    Args:
        env_config (dict): Environment configuration.

    Returns:
        AppContact: Application contact information.
    """
    return AppContact(
        name=env_config.get(EnvVariable.APP_CONTACT_NAME, ""),
        url=env_config.get(EnvVariable.APP_CONTACT_URL, ""),
        email=env_config.get(EnvVariable.APP_CONTACT_EMAIL, ""),
    )


def build_app_license(env_config: EnvConfig, /) -> AppLicense:
    """
    Build application license information.

    Args:
        env_config (dict): Environment configuration.

    Returns:
        AppLicense: Application license information.
    """
    return AppLicense(
        name=env_config.get(EnvVariable.APP_LICENSE_NAME, ""),
        url=env_config.get(EnvVariable.APP_LICENSE_URL, ""),
    )


def get_worker_processes(env_worker_processes: str, /) -> int:
    """
    Get web server worker processes.

    Args:
        env_worker_processes (str): Environment worker processes.

    Returns:
        int: Number of worker processes.
    """
    try:
        worker_processes = int(env_worker_processes)
        validate_worker_processes(worker_processes)

        if worker_processes > 0:
            return worker_processes
    except ValueError as error:
        msg = (
            f"Invalid number of worker processes: '{env_worker_processes}'. "
            "It must be a non-negative integer."
        )
        raise ValueError(msg) from error
    else:
        return get_default_worker_processes()


def validate_worker_processes(worker_processes: int, /) -> None:
    """
    Validate worker processes.

    Args:
        worker_processes (int): Number of worker processes.

    Raises:
        ValueError: Invalid number of worker processes.
    """
    if worker_processes < 0:
        msg = (
            "The number of worker processes must be a "
            f"non-negative integer, got: '{worker_processes}'."
        )
        raise ValueError(msg)


def get_default_worker_processes() -> int:
    """
    Get default number of worker processes.

    Returns:
        int: Number of worker processes.
    """
    logical_cpu_count = cpu_count()

    if logical_cpu_count is None:
        return HttpServer.MIN_WORKER_PROCESSES

    return max(HttpServer.MIN_WORKER_PROCESSES, logical_cpu_count)
