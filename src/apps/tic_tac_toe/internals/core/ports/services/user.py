"""User service abstractions."""

from abc import ABC, abstractmethod
from typing import Self

from tic_tac_toe.internals.core.domains.dtos.user import CoreChangeUserDTO, CreatedUserDTO


class UserServiceBase(ABC):
    """User service abstract class."""

    @abstractmethod
    async def create_user(self: Self, dto: CoreChangeUserDTO) -> CreatedUserDTO:
        """
        Create a new user.

        Args:
            dto (ChangeUserDTO): DTO containing information required
                to create a new user.

        Returns:
            UserDTO: A DTO representing the created user.
        """
        raise NotImplementedError
