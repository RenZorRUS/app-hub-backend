"""Application configuration."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Self

from tic_tac_toe.internals.core.consts.app import AppMode
from tic_tac_toe.internals.core.domains.configs.broker import MessageBrokerConfig
from tic_tac_toe.internals.core.domains.configs.database import DatabaseConfig
from tic_tac_toe.internals.core.domains.configs.smtp import SMTPConfig
from tic_tac_toe.internals.core.domains.configs.token import TokenConfig

type EnvConfig = Mapping[str, str]


class OnlyStrFieldsMixin:
    """Common helpers for *frozen* dataclasses with *slots*."""

    __slots__ = ()

    def __post_init__(self: Self) -> None:
        """Perform validation on the initialized fields."""
        if any(not isinstance(getattr(self, field), str) for field in self.__slots__):
            msg = "All fields must be of type 'str'."
            raise TypeError(msg)


class EmptyMixin:
    """Common helpers for *frozen* dataclasses with *slots*."""

    __slots__ = ()

    def is_empty(self, /) -> bool:
        """Check if all fields are empty."""
        return not any(getattr(self, field) for field in self.__slots__)

    def to_dict_or_none(self, /) -> dict[str, Any] | None:
        """Convert to dictionary or None."""
        if self.is_empty():
            return None

        return {field: getattr(self, field) for field in self.__slots__}


@dataclass(frozen=True, slots=True)
class AppContact(OnlyStrFieldsMixin, EmptyMixin):
    """Application contact information."""

    name: str
    url: str
    email: str


@dataclass(frozen=True, slots=True)
class AppLicense(OnlyStrFieldsMixin, EmptyMixin):
    """Application license information."""

    name: str
    url: str


@dataclass(frozen=True, slots=True)
class AppConfig:
    """Application configuration."""

    # Web Server
    recycle_worker_after_requests: int
    max_concurrent_connections: int
    worker_processes: int
    path_prefix: str
    version: str
    mode: AppMode
    host: str
    port: int

    # OpenAPI Documentaion
    title: str
    summary: str
    description: str
    contact: AppContact
    license: AppLicense
    openapi_url: str
    swagger_ui_url: str
    redoc_url: str

    # Logging
    log_level: int

    # Database
    db: DatabaseConfig

    # Message Broker
    message_broker: MessageBrokerConfig

    # JWT Token Configuration
    jwt: TokenConfig

    # SMTP Server
    smtp: SMTPConfig
