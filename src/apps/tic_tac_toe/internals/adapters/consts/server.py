"""Server constants."""

from enum import IntEnum, StrEnum


class HttpServer(IntEnum):
    """HTTP Server constants."""

    MIN_PORT = 1
    MAX_PORT = 65535
    MIN_WORKER_PROCESSES = 1


class App(StrEnum):
    """Tic Tac Toe application constants."""

    APP_DIR = "tic_tac_toe"
