"""Server configurations."""

import sys
from importlib import import_module
from pathlib import Path
from types import ModuleType
from typing import Any, cast

from fastapi import FastAPI
from fastapi.responses import ORJSONResponse
from uvicorn import Config, Server

from src.internals.adapters.configs.log import build_server_log_config
from src.internals.adapters.configs.openapi import (
    get_swagger_ui_params,
    get_tags_metadata,
)
from src.internals.adapters.consts.server import (
    AppPathPrefix,
    BuildSubAppFunction,
    HttpServer,
    SubApp,
)
from src.internals.adapters.routers.router import include_all_routers
from src.internals.core.consts.app import AppMode
from src.internals.core.domains.configs.app import AppConfig

type BaseDict = dict[str, Any]


def get_apps_dir_path(*, raise_exc_if_not_exist: bool = True) -> Path:
    """
    Get directory path containing web service apps.

    Args:
        raise_exc_if_not_exist (bool): Raise exception if apps directory does not exist.

    Raises:
        FileNotFoundError: apps directory containing web service apps does not exist.

    Returns:
        Path: Directory path containing web service apps.
    """
    current_working_dir = Path.cwd()
    apps_dir_path = current_working_dir.joinpath(SubApp.SUB_APPS_DIR_PATH)
    is_apps_dir_not_exist = not apps_dir_path.is_dir()

    if is_apps_dir_not_exist and raise_exc_if_not_exist:
        msg = (
            f"Directory '{SubApp.SUB_APPS_DIR_PATH}' containing sub apps does not exist."
        )
        raise FileNotFoundError(msg)

    return apps_dir_path


def map_to_port(env_port: str) -> int:
    """
    Map environment port to integer server port.

    Args:
        env_port (str): Environment port.

    Returns:
        int: Integer server port.
    """
    try:
        port = int(env_port)
        validate_server_port(port)
    except ValueError as error:
        msg = f"HTTP server port '{env_port}' is invalid."
        raise ValueError(msg) from error
    else:
        return port


def build_app(app_config: AppConfig, /) -> FastAPI:
    """
    Build FastAPI application.

    Returns:
        FastAPI: FastAPI application.
    """
    is_not_prod = app_config.mode is not AppMode.PROD

    openapi_url = app_config.openapi_url if is_not_prod else None
    docs_url = app_config.swagger_ui_url if is_not_prod else None
    redoc_url = app_config.redoc_url if is_not_prod else None
    swagger_ui_parameters = (
        cast("BaseDict", get_swagger_ui_params()) if is_not_prod else None
    )
    openapi_tags = cast("list[BaseDict]", get_tags_metadata()) if is_not_prod else None

    app = FastAPI(
        debug=is_not_prod,
        title=app_config.title,
        summary=app_config.summary,
        description=app_config.description,
        version=app_config.version,
        default_response_class=ORJSONResponse,
        openapi_tags=openapi_tags,
        openapi_url=openapi_url,
        docs_url=docs_url,
        redoc_url=redoc_url,
        swagger_ui_parameters=swagger_ui_parameters,
        contact=app_config.contact.to_dict_or_none(),
        license_info=app_config.license.to_dict_or_none(),
    )

    include_all_routers(app, app_config.path_prefix)
    include_all_apps(app, app_config.mode, app_config.apps_to_include)

    return app


def build_uvicorn_server(app_config: AppConfig, app: FastAPI, /) -> Server:
    """
    Build Uvicorn ASGI web server.

    Args:
        app_config (AppConfig): Application configuration.
        app (FastAPI): FastAPI application.

    Returns:
        Server: Uvicorn ASGI web server.
    """
    server_config = build_univcorn_config(app_config, app)
    return Server(config=server_config)


def build_univcorn_config(app_config: AppConfig, app: FastAPI, /) -> Config:
    """
    Build Uvicorn server configuration.

    Args:
        app_config (AppConfig): Application configuration.
        app (FastAPI): FastAPI application.

    Returns:
        Config: Uvicorn server configuration.
    """
    return Config(
        app,
        app_config.host,
        app_config.port,
        loop="uvloop",
        http="httptools",
        ws="websockets",
        lifespan="auto",
        log_config=build_server_log_config(app_config.mode, app_config.log_level),
        log_level=app_config.log_level,
        interface="asgi3",
        workers=app_config.worker_processes,
        limit_concurrency=app_config.max_concurrent_connections,
        limit_max_requests=app_config.recycle_worker_after_requests,
    )


def validate_server_port(port: int) -> None:
    """
    Validate server port.

    Args:
        port (int): Server port.

    Raises:
        ValueError: Server port is invalid.
    """
    if not HttpServer.MIN_PORT <= port <= HttpServer.MAX_PORT:
        msg = (
            "The port must be an integer in the range "
            f"from {HttpServer.MIN_PORT} to {HttpServer.MAX_PORT}."
        )
        raise ValueError(msg)


def include_all_apps(
    app: FastAPI, app_mode: AppMode, apps_to_include: list[str], /
) -> None:
    """
    Include all apps to App Hub Backend FastAPI application.

    Args:
        app (FastAPI): FastAPI application.
        app_mode (AppMode): Application mode.
        apps_to_include (list[str]): List of apps to include.
    """
    if apps_to_include:
        check_or_set_apps_import_path()

    errors: list[ImportError | AttributeError] = []

    for app_dir in apps_to_include:
        app_module_path = f"src.apps.{app_dir}.{SubApp.APP_MODULE_NAME}"

        app_module, error = safe_import_module(app_module_path)
        if error is not None:
            errors.append(error)
            continue

        build_sub_app, error = safe_get_attribute(
            app_module, SubApp.BUILD_APP_FUNCTION_NAME
        )
        if error is not None:
            errors.append(error)
            continue

        sub_app = cast("BuildSubAppFunction", build_sub_app)(app_mode)
        app_path_prefix = get_sub_app_path_prefix_to_mount(app_dir)

        app.mount(app_path_prefix, sub_app)

    if errors:
        msg = "Failed to include apps to App Hub Backend FastAPI application."
        raise ExceptionGroup(msg, errors)


def get_sub_app_path_prefix_to_mount(app_dir: str) -> AppPathPrefix:
    """
    Get path prefix to mount the sub app.

    Args:
        app_dir (str): App directory name.

    Returns:
        AppPathPrefix: Path prefix to mount the sub app.

    Raises:
        ValueError: Path prefix to mount the sub app is not specified.
    """
    try:
        app_dir_upper = app_dir.upper()
        app_mount_prefix = AppPathPrefix[app_dir_upper]
    except KeyError as error:
        msg = f"Path prefix to mount the sub app '{app_dir}' is not specified."
        raise ValueError(msg) from error
    else:
        return app_mount_prefix


def safe_import_module(
    name: str, package: str | None = None, /
) -> tuple[ModuleType, None] | tuple[None, ImportError]:
    """
    Safely imports module without raising an exception.

    Args:
        name (str): Module name.
        package (str | None): Module package.

    Returns:
        tuple[ModuleType, None] | tuple[None, ImportError]: Module or ImportError.
    """
    if name == "":
        error = ImportError(name=name)
        error.msg = "Module name is empty"
        return None, error

    try:
        module = import_module(name, package)
    except ImportError as error:
        return None, error
    else:
        return module, None


def safe_get_attribute(
    obj: object, name: str, /
) -> tuple[Any, None] | tuple[None, AttributeError]:
    """
    Safely gets attribute from object without raising an exception.

    Args:
        obj (object): Any python object.
        name (str): Attribute name.

    Returns:
        tuple[object | None, AttributeError | None]: Attribute or AttributeError.
    """
    try:
        attribute = getattr(obj, name)
    except AttributeError as error:
        return None, error
    else:
        return attribute, None


def check_or_set_apps_import_path() -> None:
    """
    Add 'src/apps' directory to the import system paths to support sub-apps imports.

    This is necessary because sub-apps use imports relative to their root package
    (e.g. 'tic_tac_toe.internals') instead of 'src'.
    """
    is_apps_path_set = any(path.endswith(SubApp.SUB_APPS_DIR_PATH) for path in sys.path)

    if not is_apps_path_set:
        apps_path = get_apps_dir_path()
        apps_posix_path = apps_path.as_posix()
        sys.path.insert(0, apps_posix_path)
