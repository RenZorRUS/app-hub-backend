"""Contains the database configurations of the Tic Tac Toe application."""

from collections.abc import AsyncGenerator, Awaitable, Callable
from functools import cache, wraps
from typing import Literal, ParamSpec, Self, TypeVar

from alembic.command import upgrade as alembic_upgrade
from alembic.config import Config as AlembicConfig
from sqlalchemy import Connection, text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import AsyncAdaptedQueuePool
from tic_tac_toe.internals.adapters.consts.database import IsolationLevel
from tic_tac_toe.internals.core.consts.app import AppMode
from tic_tac_toe.internals.core.domains.configs.database import DatabaseConfig
from tic_tac_toe.internals.core.ports.loggers.log import LoggerBase
from tic_tac_toe.internals.utils.errors import raise_runtime_error

type DBResourceToCheck = Literal["engine", "session_factory", "logger"]

P = ParamSpec("P")
R = TypeVar("R")


def _handle_unknown_exc(func: Callable[P, Awaitable[R]], /) -> Callable[P, Awaitable[R]]:  # noqa: UP047
    """Return a wrapper that handles unknown exceptions."""

    @wraps(func)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            result = await func(*args, **kwargs)
        except ConnectionRefusedError as error:
            msg = (
                f"An error occurred while connecting to the database. "
                f"{error.__class__.__name__}: {error}"
            )
            raise RuntimeError(msg) from error
        except Exception as exc:
            msg = (
                f"An error occurred while performing a database operation. "
                f"{exc.__class__.__name__}: {exc}"
            )
            raise RuntimeError(msg) from exc
        else:
            return result

    return wrapper


class AsyncSQLAlchemyDB:
    """SQLAlchemy asynchronous database helper."""

    __slots__ = ("_engine", "_logger", "_session_factory")

    def __init__(
        self: Self, mode: AppMode, config: DatabaseConfig, logger: LoggerBase, /
    ) -> None:
        """
        Initialize the database engine and session factory.

        Args:
            mode (AppMode): Application mode.
            config (DBConfig): Database configuration.
            logger (LoggerBase): Logger instance.
        """
        self._logger = logger
        self._engine = self._create_db_async_engine(mode, config)
        self._session_factory = self._create_db_async_session_factory(self._engine)

    @_handle_unknown_exc
    async def check_db_connection(self: Self, /) -> None:
        """Check the database connection."""
        async with self._engine.connect() as connection:
            test_select = text("SELECT 1")
            await connection.execute(test_select)
        self._logger.info("Database connection checked successfully.")

    @_handle_unknown_exc
    async def close_engine(self: Self, /) -> None:
        """Close the database engine."""
        await self._engine.dispose()
        self._logger.info("Database engine closed successfully.")

    async def get_session(self: Self, /) -> AsyncGenerator[AsyncSession]:
        """Create a new database async session."""
        async with self._session_factory() as session:
            yield session

    async def apply_db_migrations(self: Self, config: AlembicConfig, /) -> None:
        """
        Apply database migrations using Alembic tool.

        Args:
            config (Config): Alembic configuration.
        """
        async with self._engine.begin() as connection:
            await connection.run_sync(AsyncSQLAlchemyDB._run_alembic_upgrade, config)
        self._logger.info("Database migrations applied successfully.")

    @staticmethod
    def _run_alembic_upgrade(connection: Connection, config: AlembicConfig, /) -> None:
        """
        Run database migrations using Alembic tool.

        Args:
            connection (Connection): Database connection.
            config (Config): Alembic configuration.
        """
        try:
            config.attributes["connection"] = connection
            alembic_upgrade(config, "head")
        except Exception as exc:  # noqa: BLE001
            msg = "Unhandled exception occurred during applying database migrations."
            raise_runtime_error(msg, exc)

    @staticmethod
    def _create_db_async_engine(mode: AppMode, config: DatabaseConfig, /) -> AsyncEngine:
        """
        Create an asynchronous database engine.

        Central source of DB connections, providing both a connection factory as well as \
            a holding space called a connection pool for these DB connections.

        Args:
            mode (AppMode): Application mode.
            config (DBConfig): Database configuration.

        Returns:
            AsyncEngine: Asynchronous database engine.
        """
        is_not_prod = mode is not AppMode.PROD

        return create_async_engine(
            config.url,
            echo=is_not_prod,
            echo_pool=is_not_prod,
            enable_from_linting=is_not_prod,
            hide_parameters=not is_not_prod,
            isolation_level=IsolationLevel.READ_COMMITTED,
            max_overflow=config.max_pool_overflow,
            poolclass=AsyncAdaptedQueuePool,
            pool_pre_ping=True,
            pool_size=config.pool_size,
            pool_recycle=config.pool_recycle_sec,
            pool_reset_on_return="rollback",
            pool_timeout=config.pool_timeout_sec,
            pool_use_lifo=True,
            use_insertmanyvalues=True,
        )

    @staticmethod
    def _create_db_async_session_factory(
        engine: AsyncEngine, /
    ) -> async_sessionmaker[AsyncSession]:
        """
        Create an asynchronous database session factory.

        Args:
            engine (AsyncEngine): Asynchronous database engine.

        Returns:
            async_sessionmaker[AsyncSession]: Asynchronous database session factory.
        """
        return async_sessionmaker(
            engine,
            class_=AsyncSession,
            # If True, before any SELECT, SQLAlchemy automatically calls session.flush()
            # to push pending changes to the DB.
            autoflush=False,
            # If Ture, after commit(), every object becomes expired.
            # Any attribute access triggers a new SELECT.
            expire_on_commit=False,
        )


@cache
def get_database(
    mode: AppMode, config: DatabaseConfig, logger: LoggerBase, /
) -> AsyncSQLAlchemyDB:
    """
    Get the database instance.

    Args:
        mode (AppMode): Application mode.
        config (DBConfig): Database configuration.
        logger (LoggerBase): Logger instance.

    Returns:
        AsyncSQLAlchemyDB: Database instance.
    """
    return AsyncSQLAlchemyDB(mode, config, logger)
