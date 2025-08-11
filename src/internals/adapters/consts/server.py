"""Server constants."""

from collections.abc import Callable
from enum import IntEnum, StrEnum

from fastapi import FastAPI

from src.internals.core.consts.app import AppMode

type BuildSubAppFunction = Callable[[AppMode], FastAPI]


class HttpServer(IntEnum):
    """HTTP Server constants."""

    MIN_WORKER_PROCESSES = 1
    MIN_PORT = 1
    MAX_PORT = 65535


class AppPathPrefix(StrEnum):
    """App Hub Backend apps path prefixes."""

    TIC_TAC_TOE = "/tic-tac-toe"


class SubApp(StrEnum):
    """App Hub Backend sub-apps constants."""

    SUB_APPS_DIR_PATH = "src/apps"
    BUILD_APP_FUNCTION_NAME = "build_app_as_dependency"
    APP_MODULE_NAME = "app"
