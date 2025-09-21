"""Server configurations."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any, cast

from alembic.config import Config as AlembicConfig
from fastapi import FastAPI
from fastapi.responses import ORJSONResponse
from tic_tac_toe.internals.adapters.configs.broker import get_rabbit_mq
from tic_tac_toe.internals.adapters.configs.database import (
    get_database,
)
from tic_tac_toe.internals.adapters.configs.dependencies import (
    setup_singleton_ioc_depenencies,
)
from tic_tac_toe.internals.adapters.configs.log import (
    build_server_log_config,
    build_std_logger,
)
from tic_tac_toe.internals.adapters.configs.loop import get_or_create_uv_loop
from tic_tac_toe.internals.adapters.configs.openapi import (
    get_swagger_ui_params,
    get_tags_metadata,
)
from tic_tac_toe.internals.adapters.configs.smtp import check_smtp_connection
from tic_tac_toe.internals.adapters.consts.database import Alembic
from tic_tac_toe.internals.adapters.routers.router import include_all_routers
from tic_tac_toe.internals.core.consts.app import AppMode
from tic_tac_toe.internals.core.domains.configs.app import AppConfig
from tic_tac_toe.internals.utils.file import get_cwd_posix_path
from uvicorn import Config, Server

type BaseDict = dict[str, Any]


@asynccontextmanager
async def _lifespan(app: FastAPI, /) -> AsyncGenerator[None]:
    """Execute logic before the app starts up and when the app is shutting down."""
    config: AppConfig = app.state.config

    event_loop = get_or_create_uv_loop()
    alembic_config_path = get_cwd_posix_path(Alembic.CONFIG_FILE_NAME)
    alembic_config = AlembicConfig(alembic_config_path)

    logger = build_std_logger(config.mode, config.log_level)
    database = get_database(config.mode, config.db, logger)
    rabbit_mq = get_rabbit_mq(config.message_broker, event_loop, logger)

    await database.check_db_connection()
    await database.apply_db_migrations(alembic_config)
    await rabbit_mq.init_resources()
    await check_smtp_connection(config.smtp, logger)

    # TODO: Fix jinja
    await setup_singleton_ioc_depenencies(
        app,
        config,
        logger=logger,
        database=database,
        rabbit_mq=rabbit_mq,
        event_loop=event_loop,
    )

    yield

    await database.close_engine()
    await rabbit_mq.close()


def build_app(config: AppConfig, /) -> FastAPI:
    """
    Build FastAPI application.

    Args:
        config (AppConfig): Application configuration.

    Returns:
        FastAPI: FastAPI application.
    """
    is_not_prod = config.mode is not AppMode.PROD

    openapi_url = config.openapi_url if is_not_prod else None
    docs_url = config.swagger_ui_url if is_not_prod else None
    redoc_url = config.redoc_url if is_not_prod else None
    swagger_ui_parameters = (
        cast("BaseDict", get_swagger_ui_params()) if is_not_prod else None
    )
    openapi_tags = cast("list[BaseDict]", get_tags_metadata()) if is_not_prod else None

    app = FastAPI(
        debug=is_not_prod,
        title=config.title,
        summary=config.summary,
        description=config.description,
        version=config.version,
        default_response_class=ORJSONResponse,
        openapi_tags=openapi_tags,
        openapi_url=openapi_url,
        docs_url=docs_url,
        redoc_url=redoc_url,
        lifespan=_lifespan,
        swagger_ui_parameters=swagger_ui_parameters,
        contact=config.contact.to_dict_or_none(),
        license_info=config.license.to_dict_or_none(),
    )

    app.state.config = config  # Used by `lifespan`

    include_all_routers(app, config.path_prefix)

    return app


def build_uvicorn_server(config: AppConfig, app: FastAPI, /) -> Server:
    """
    Build Uvicorn ASGI web server.

    Args:
        config (AppConfig): Application configuration.
        app (FastAPI): FastAPI application.

    Returns:
        Server: Uvicorn ASGI web server.
    """
    server_config = _build_univcorn_config(config, app)
    return Server(config=server_config)


def _build_univcorn_config(config: AppConfig, app: FastAPI, /) -> Config:
    """
    Build Uvicorn server configuration.

    Args:
        config (AppConfig): Application configuration.
        app (FastAPI): FastAPI application.

    Returns:
        Config: Uvicorn server configuration.
    """
    return Config(
        app,
        config.host,
        config.port,
        loop="uvloop",
        http="httptools",
        ws="websockets",
        lifespan="auto",
        log_config=build_server_log_config(config.mode, config.log_level),
        log_level=config.log_level,
        interface="asgi3",
        workers=config.worker_processes,
        limit_concurrency=config.max_concurrent_connections,
        limit_max_requests=config.recycle_worker_after_requests,
    )
