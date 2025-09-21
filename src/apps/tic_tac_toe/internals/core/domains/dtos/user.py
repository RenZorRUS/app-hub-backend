"""Contains core user data transfer objects (DTOs) of the Tic Tac Toe application."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class CoreChangeUserDTO:
    """DTO for changing a user (create or update)."""

    name: str
    email: str
    password: str


@dataclass(frozen=True, slots=True)
class CoreUserDTO:
    """Response user DTO."""

    id: int
    name: str
    email: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    last_login_at: datetime


@dataclass(frozen=True, slots=True)
class CreatedUserDTO:
    """Response created user DTO."""

    user: CoreUserDTO
    access_token: str
    refresh_token: str
