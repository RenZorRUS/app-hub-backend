"""Tic Tac Toe Backend API entry point."""

from fastapi import FastAPI
from tic_tac_toe.internals.adapters.configs.env import get_app_mode, load_app_config
from tic_tac_toe.internals.adapters.configs.log import (
    build_std_logger,
    configure_db_loggers,
    reduce_collected_log_info,
)
from tic_tac_toe.internals.adapters.configs.loop import install_uvloop
from tic_tac_toe.internals.adapters.configs.server import (
    build_app,
    build_uvicorn_server,
)
from tic_tac_toe.internals.core.consts.app import AppMode


def build_app_as_dependency(app_mode: AppMode) -> FastAPI:
    """
    Build a FastAPI app to be injected as a dependency into another FastAPI app.

    Args:
        app_mode (AppMode): Application mode.

    Returns:
        FastAPI: FastAPI application.
    """
    app_config = load_app_config(app_mode)
    return build_app(app_config)


def main() -> None:
    """Application entry point."""
    install_uvloop()

    app_mode = get_app_mode()
    app_config = load_app_config(app_mode)

    if app_mode is AppMode.PROD:
        reduce_collected_log_info()

    configure_db_loggers(app_mode, app_config.log_level)

    logger = build_std_logger(app_mode, app_config.log_level)
    logger.info("Application configuration loaded for %s mode", app_config.mode.name)

    app = build_app(app_config)
    logger.info("FastAPI application built")

    uvicorn_server = build_uvicorn_server(app_config, app)
    logger.info("Uvicorn server built")

    uvicorn_server.run()


if __name__ == "__main__":
    main()
