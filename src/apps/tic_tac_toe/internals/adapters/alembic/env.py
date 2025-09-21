"""
Script that is run whenever the alembic migration tool is invoked.

It contains instructions to configure and generate a SQLAlchemy engine,
procure a connection from that engine along with a transaction,
and then invoke the migration engine,
using the connection as a source of database connectivity.
"""

from asyncio import run as asyncio_run
from logging.config import fileConfig
from typing import TYPE_CHECKING, Final

from alembic import context
from alembic.config import Config as AlembicConfig
from sqlalchemy import MetaData, pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config
from tic_tac_toe.internals.adapters.configs.env import get_app_mode, load_env_config
from tic_tac_toe.internals.adapters.configs.loop import (
    get_or_create_uv_loop,
)
from tic_tac_toe.internals.adapters.configs.url import (
    build_url_by_template,
)
from tic_tac_toe.internals.adapters.consts.data import Encoding
from tic_tac_toe.internals.adapters.consts.database import Alembic
from tic_tac_toe.internals.adapters.consts.env import DefaultEnvValue
from tic_tac_toe.internals.adapters.consts.server import App
from tic_tac_toe.internals.adapters.models import SqlModelBase

if TYPE_CHECKING:
    from collections.abc import Awaitable

CREATE_SCHEMA_QUERY: Final = f"CREATE SCHEMA IF NOT EXISTS {App.NAME}"


def run_migrations_offline(config: AlembicConfig, metadata: MetaData, /) -> None:
    """
    Run migrations in 'offline' mode.

    This configures the context with just a URL and not an Engine, though an Engine
    is acceptable here as well.
    By skipping the Engine creation we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the script output.

    Args:
        config (AlembicConfig): Alembic configuration.
        metadata (MetaData): MetaData collecting all SQLAlchemy tables, \
            used for 'autogenerate' support
    """
    db_url = _get_db_url(config)

    context.configure(
        url=db_url,
        output_encoding=Encoding.UTF_8,
        dialect_opts={"paramstyle": "named"},
        literal_binds=True,
        target_metadata=metadata,
        version_table_schema=App.NAME,
    )

    with context.begin_transaction():
        context.execute(CREATE_SCHEMA_QUERY)
        context.run_migrations()


def run_migrations_online(config: AlembicConfig, metadata: MetaData, /) -> None:
    """
    Run migrations in 'online' mode.

    Sets up the necessary configurations and executes the migrations
    using an asynchronous engine.

    Args:
        config (AlembicConfig): Alembic configuration.
        metadata (MetaData): MetaData collecting all SQLAlchemy tables, \
            used for 'autogenerate' support
    """
    # If we are running migrations programmatically, i.e. not from command line
    if connection := config.attributes.get("connection", None):
        _do_run_migrations(connection, metadata)
        return

    coroutine: Awaitable[None] = _run_async_migrations(config, metadata)
    asyncio_run(coroutine, loop_factory=get_or_create_uv_loop)


def _get_db_url(config: AlembicConfig, /) -> str:
    """
    Get database URL from configuration.

    Args:
        config (AlembicConfig): Alembic configuration.

    Returns:
        str: Database URL.
    """
    app_mode = get_app_mode()
    env_config = load_env_config(app_mode)
    url_or_template = config.get_main_option(
        Alembic.SQLALCHEMY_DB_URL_FIELD, DefaultEnvValue.DB_URL_TEMPLATE
    )

    return build_url_by_template(env_config, url_or_template)


def _do_run_migrations(connection: Connection, metadata: MetaData, /) -> None:
    """
    Run migrations in 'online' mode.

    Args:
        connection (Connection): Database connection.
        metadata (MetaData): MetaData collecting all SQLAlchemy tables, \
            used for 'autogenerate' support
    """
    context.configure(
        connection=connection,
        target_metadata=metadata,
        version_table_schema=App.NAME,
    )

    with context.begin_transaction():
        context.execute(CREATE_SCHEMA_QUERY)
        context.run_migrations()


async def _run_async_migrations(config: AlembicConfig, metadata: MetaData, /) -> None:
    """
    Run migrations in 'online' mode.

    Sets up the necessary configurations and executes the migrations
    using an asynchronous engine.

    Args:
        config (AlembicConfig): Alembic configuration.
        metadata (MetaData): MetaData collecting all SQLAlchemy tables, \
            used for 'autogenerate' support
    """
    engine_config = config.get_section(config.config_ini_section, {})
    engine_config[Alembic.SQLALCHEMY_DB_URL_FIELD] = _get_db_url(config)

    engine = async_engine_from_config(
        engine_config,
        prefix=Alembic.PREFFIX,
        poolclass=pool.NullPool,
    )

    try:
        async with engine.connect() as connection:
            await connection.run_sync(lambda conn: _do_run_migrations(conn, metadata))
    except Exception as exc:
        msg = (
            "An unexpected error occurred while running database migrations. "
            f"{exc.__class__.__name__}: {exc}"
        )
        raise RuntimeError(msg) from exc
    finally:
        await engine.dispose()


# This is the Alembic Config object, which provides access to the values
# within the .ini file in use.
config: AlembicConfig = context.config

# Interpret the config file for Python logging, sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

if context.is_offline_mode():
    run_migrations_offline(config, SqlModelBase.metadata)
else:
    run_migrations_online(config, SqlModelBase.metadata)
