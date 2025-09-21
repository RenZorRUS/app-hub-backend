"""Server constants."""

from enum import IntEnum, StrEnum


class WebServer(IntEnum):
    """Web server constants."""

    MIN_PORT = 1
    MAX_PORT = 65535
    MIN_WORKER_PROCESSES = 1
    MIN_DB_CONNECTIONS = 1


class App(StrEnum):
    """Tic Tac Toe application constants."""

    NAME = "tic_tac_toe"
    DIR = "tic_tac_toe"
