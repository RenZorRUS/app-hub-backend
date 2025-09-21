"""Contains the core user validator implementations of Tic Tac Toe application."""

from typing import Self, cast

from tic_tac_toe.internals.core.domains.dtos.filters import (
    FilterOptions,
    Filters,
    FilterStr,
    Or,
)
from tic_tac_toe.internals.core.domains.models.user import User
from tic_tac_toe.internals.core.exceptions.user import (
    UserAlreadyExistsError,
    UserValidationError,
)
from tic_tac_toe.internals.core.ports.repositories.user import (
    FilterUser,
    UserRepositoryBase,
)
from tic_tac_toe.internals.core.ports.validators.user import (
    CoreChangeUserDTO,
    UserValidatorBase,
)


class UserValidator(UserValidatorBase):
    """User validator implementation."""

    __slots__ = ("_repository",)

    def __init__(self: Self, repository: UserRepositoryBase, /) -> None:
        """Initialize the user validator."""
        self._repository = repository

    async def validate_new_user(self: Self, dto: CoreChangeUserDTO) -> None:
        """Validate a new user DTO."""
        errors: list[UserAlreadyExistsError] = []

        users = await self._find_users_with_new_user_credentials(dto)
        for user in users:
            if user.name == dto.name:
                msg = f"User with name: '{dto.name}' already exists."
                error = UserAlreadyExistsError(msg)
                errors.append(error)

            if user.email == dto.email:
                msg = f"User with email: '{dto.email}' already exists."
                error = UserAlreadyExistsError(msg)
                errors.append(error)

        if errors:
            msg = "User already exists with one of the provided credentials."
            raise UserValidationError(msg, errors)

    async def _find_users_with_new_user_credentials(
        self: Self, dto: CoreChangeUserDTO
    ) -> tuple[User, ...]:
        """
        Find users with new user credentials.

        Args:
            dto (ChangeUserDTO): New user DTO.

        Returns:
            tuple[User, ...]: Users with new user credentials.
        """
        query_users = self._filter_by_name_or_email(dto)
        query_options = FilterOptions(where=query_users, limit=2)
        return await self._repository.find_many(query_options)

    @staticmethod
    def _filter_by_name_or_email(dto: CoreChangeUserDTO) -> Or:
        """
        Get user query filter by name or email.

        Args:
            dto (ChangeUserDTO): User DTO.

        Returns:
            Or: User filter by name or email.
        """
        find_user_by_name = FilterUser(name=FilterStr(equal=dto.name))
        find_user_by_email = FilterUser(email=FilterStr(equal=dto.email))

        return Or(
            (
                cast("Filters", find_user_by_name),
                cast("Filters", find_user_by_email),
            )
        )
