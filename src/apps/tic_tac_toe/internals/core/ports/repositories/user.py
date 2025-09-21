"""Contains user repositories abstractions of the Tic Tac Toe application."""

from abc import ABC, abstractmethod
from typing import Self

from tic_tac_toe.internals.core.domains.dtos.filters import (
    FilterOptions,
)
from tic_tac_toe.internals.core.domains.filters.user import FilterUser
from tic_tac_toe.internals.core.domains.models.user import User


class UserRepositoryBase(ABC):
    """User repository abstract class."""

    @abstractmethod
    async def create(self: Self, dto: User) -> User:
        """
        Create a new user.

        Args:
            dto (User): User to create.

        Returns:
            User: The created user.
        """
        raise NotImplementedError

    @abstractmethod
    async def update(self: Self, dto: User, options: FilterUser) -> User:
        """
        Update an existing user.

        Args:
            dto (User): User to update.
            options (FindUserOptions): Options for filtering the user to update.

        Returns:
            User: The updated user.
        """
        raise NotImplementedError

    @abstractmethod
    async def find_one(self: Self, options: FilterUser) -> User | None:
        """
        Find one user.

        Args:
            options (FindUserOptions): Options for finding a user.

        Returns:
            User | None: The found user or None if not found.
        """
        raise NotImplementedError

    @abstractmethod
    async def find_many(self: Self, options: FilterOptions) -> tuple[User, ...]:
        """
        Find many users.

        Args:
            options (FindUserOptions): Options for finding users.

        Returns:
            list[User]: A list of found users.
        """
        raise NotImplementedError

    @abstractmethod
    async def soft_delete(self: Self, options: FilterUser) -> None:
        """
        Softly delete a user (set deleted_at).

        Args:
            options (FindUserOptions): Options for finding a user.
        """
        raise NotImplementedError

    @abstractmethod
    async def hard_delete(self: Self, options: FilterUser) -> None:
        """
        Delete a user permanently.

        Args:
            options (FindUserOptions): Options for finding a user.
        """
        raise NotImplementedError
