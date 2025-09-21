"""Contains user data transfer objects (DTOs) of the Tic Tac Toe application."""

from datetime import datetime
from typing import Self

from pydantic import BaseModel, ConfigDict
from tic_tac_toe.internals.core.domains.dtos.user import CoreChangeUserDTO, CoreUserDTO


class DTOBase(BaseModel):
    """Base DTO."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        frozen=True,
        strict=True,
    )


class ChangeUserDTO(DTOBase):
    """DTO for changing a user (create or update)."""

    name: str
    email: str
    password: str

    def to_core(self: Self) -> CoreChangeUserDTO:
        """Convert to core change user DTO."""
        return CoreChangeUserDTO(
            name=self.name,
            email=self.email,
            password=self.password,
        )


class UserDTO(DTOBase):
    """Response user DTO."""

    id: int
    name: str
    email: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    last_login_at: datetime

    @staticmethod
    def from_core(dto: CoreUserDTO, /) -> "UserDTO":
        """Convert to core user DTO."""
        return UserDTO(
            id=dto.id,
            name=dto.name,
            email=dto.email,
            is_active=dto.is_active,
            created_at=dto.created_at,
            updated_at=dto.updated_at,
            last_login_at=dto.last_login_at,
        )
