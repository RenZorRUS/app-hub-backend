"""Contains the user controller of the Tic Tac Toe application."""

from typing import Annotated

from fastapi import Depends
from tic_tac_toe.internals.adapters.configs.dependencies import get_user_service
from tic_tac_toe.internals.adapters.dtos.user import ChangeUserDTO
from tic_tac_toe.internals.core.domains.dtos.user import CreatedUserDTO
from tic_tac_toe.internals.core.services.user import UserServiceBase

UserServiceDependency = Annotated[UserServiceBase, Depends(get_user_service)]


class UserController:
    """User controller of the Tic Tac Toe application."""

    @staticmethod
    async def create_user(
        dto: ChangeUserDTO,
        user_service: UserServiceDependency,
    ) -> CreatedUserDTO:
        """Create user endpoint."""
        core_dto = dto.to_core()
        return await user_service.create_user(core_dto)
