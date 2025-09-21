"""Contains the FastAPI dependencies of the Tic Tac Toe application."""

from asyncio import AbstractEventLoop
from collections.abc import AsyncGenerator, Callable
from contextlib import asynccontextmanager
from typing import Annotated, Any, Self

from fastapi import Depends, FastAPI
from tic_tac_toe.internals.adapters.configs.broker import AsyncRabbitMQ, get_rabbit_mq
from tic_tac_toe.internals.adapters.configs.crypto import get_default_argon2_params
from tic_tac_toe.internals.adapters.configs.database import (
    AsyncSQLAlchemyDB,
    get_database,
)
from tic_tac_toe.internals.adapters.configs.jinja import build_jinja_env
from tic_tac_toe.internals.adapters.configs.log import build_std_logger
from tic_tac_toe.internals.adapters.configs.loop import get_or_create_uv_loop
from tic_tac_toe.internals.adapters.publishers.email import RabbitMQEmailPublisher
from tic_tac_toe.internals.adapters.repositories.user import UserRepository
from tic_tac_toe.internals.adapters.services.crypto import Argon2CryptoService
from tic_tac_toe.internals.adapters.services.email import (
    get_aiosmtp_email_service,
)
from tic_tac_toe.internals.adapters.services.jwt import JWTService
from tic_tac_toe.internals.core.domains.configs.app import AppConfig
from tic_tac_toe.internals.core.domains.dtos.messages.email import MBEmailVerificationDTO
from tic_tac_toe.internals.core.ports.loggers.log import LoggerBase
from tic_tac_toe.internals.core.ports.publishers.email import EmailPublisherBase
from tic_tac_toe.internals.core.ports.services.crypto import CryptoServiceBase
from tic_tac_toe.internals.core.ports.services.email import EmailServiceBase
from tic_tac_toe.internals.core.ports.services.token import TokenServiceBase
from tic_tac_toe.internals.core.services.user import UserService
from tic_tac_toe.internals.core.validators.user import UserValidator


class Stub:
    """
    Stub is a placeholder for a FastAPI dependency.

    You need to replace with a real implementation when you're starting your application.
    """

    __slots__ = ("_dependency",)

    def __init__(self: Self, dependency: Callable[..., Any], /) -> None:
        """Initialize stub dependency abstraction."""
        self._dependency = dependency

    def __call__(self: Self, /) -> None:
        """
        Raise an error if forgot to replace with a real implementation.

        When starting the FastAPI.
        """
        msg = f"You forgot to register: '{self._dependency}' implementation."
        raise NotImplementedError(msg)

    def __hash__(self: Self, /) -> int:
        """Trick app.dependency_overrides to consider Stub as a real dependency."""
        return hash(self._dependency)

    def __eq__(self: Self, value: object, /) -> bool:
        """Trick app.dependency_overrides to consider Stub as a real dependency."""
        if isinstance(value, Stub):
            return self._dependency == value._dependency
        return self._dependency == value


async def setup_singleton_ioc_depenencies(  # noqa: PLR0913
    app: FastAPI,
    config: AppConfig,
    /,
    *,
    logger: LoggerBase | None = None,
    event_loop: AbstractEventLoop | None = None,
    database: AsyncSQLAlchemyDB | None = None,
    rabbit_mq: AsyncRabbitMQ | None = None,
) -> None:
    """
    Set up singleton (app level) FastAPI dependencies used by `Depends`.

    Args:
        app (FastAPI): FastAPI application.
        config (AppConfig): Application configuration.
        logger (LoggerBase | None): Logger instance.
        event_loop (AbstractEventLoop | None): Event loop used by connection.
        database (AsyncSQLAlchemyDB | None): Database instance.
        rabbit_mq (AsyncRabbitMQ | None): Message broker instance.

    Returns:
        FastAPI: FastAPI application.
    """
    event_loop = event_loop or get_or_create_uv_loop()
    logger = logger or build_std_logger(config.mode, config.log_level)
    database = database or get_database(config.mode, config.db, logger)
    rabbit_mq = rabbit_mq or get_rabbit_mq(config.message_broker, event_loop, logger)

    email_publisher = RabbitMQEmailPublisher(rabbit_mq)

    jinja = build_jinja_env(config.smtp.email_templates_dir, config.mode)
    email_service = get_aiosmtp_email_service(config, jinja, logger)

    # FIXME: test
    dto = MBEmailVerificationDTO("zubokroman2003@gmail.com", "secret")
    await email_service.send_email_verify_message(dto)
    # FIXME: test

    crypto_params = get_default_argon2_params()
    crypto_service = Argon2CryptoService(crypto_params)

    token_service = JWTService(config.jwt, logger)

    app.dependency_overrides.update(
        {
            EmailPublisherBase: lambda: email_publisher,
            EmailServiceBase: lambda: email_service,
            CryptoServiceBase: lambda: crypto_service,
            TokenServiceBase: lambda: token_service,
            AsyncSQLAlchemyDB: lambda: database,
        }
    )


@asynccontextmanager
async def get_user_service(
    database: Annotated[AsyncSQLAlchemyDB, Depends(Stub(AsyncSQLAlchemyDB))],
    crypto_service: Annotated[CryptoServiceBase, Depends()],
    email_publisher: Annotated[EmailPublisherBase, Depends()],
    token_service: Annotated[TokenServiceBase, Depends()],
) -> AsyncGenerator[UserService]:
    """Get user service instance."""
    async for session in database.get_session():
        user_repository = UserRepository(session)
        user_validator = UserValidator(user_repository)

        yield UserService(
            user_validator,
            user_repository,
            crypto_service,
            email_publisher,
            token_service,
        )
