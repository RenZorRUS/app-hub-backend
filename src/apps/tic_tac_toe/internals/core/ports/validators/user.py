"""Contains user validators abstractions of the Tic Tac Toe application."""

from abc import ABC, abstractmethod
from typing import Self

from tic_tac_toe.internals.core.domains.dtos.user import CoreChangeUserDTO


class UserValidatorBase(ABC):
    """User validator abstract class."""

    @abstractmethod
    async def validate_new_user(self: Self, dto: CoreChangeUserDTO) -> None:
        """
        Validate a new user DTO.

        Args:
            dto (ChangeUserDTO): User DTO to validate.
        """
        raise NotImplementedError
