"""Contains the database constants of the Tic Tac Toe application."""

from enum import StrEnum


class IsolationLevel(StrEnum):
    """Transaction isolation levels."""

    READ_UNCOMMITTED = "READ UNCOMMITTED"
    READ_COMMITTED = "READ COMMITTED"
    REPEATABLE_READ = "REPEATABLE READ"
    SERIALIZABLE = "SERIALIZABLE"
    AUTOCOMMIT = "AUTOCOMMIT"


class Alembic(StrEnum):
    """Alembic constants."""

    PREFFIX = "sqlalchemy."
    CONFIG_FILE_NAME = "alembic.ini"
    SQLALCHEMY_DB_URL_FIELD = f"{PREFFIX}url"
