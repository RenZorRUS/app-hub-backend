"""Server configurations."""

from typing import Any, cast

from fastapi import FastAPI
from fastapi.responses import ORJSONResponse
from tic_tac_toe.internals.adapters.configs.log import build_server_log_config
from tic_tac_toe.internals.adapters.configs.openapi import (
    get_swagger_ui_params,
    get_tags_metadata,
)
from tic_tac_toe.internals.adapters.consts.server import HttpServer
from tic_tac_toe.internals.adapters.routers.router import include_all_routers
from tic_tac_toe.internals.core.consts.app import AppMode
from tic_tac_toe.internals.core.domains.configs.app import AppConfig
from uvicorn import Config, Server

type BaseDict = dict[str, Any]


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
