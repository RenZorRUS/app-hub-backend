"""Contains the user repositories implementations of the Tic Tac Toe application."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, Self, cast

from sqlalchemy.ext.asyncio import AsyncSession
from tic_tac_toe.internals.adapters.models.user import User
from tic_tac_toe.internals.adapters.queries.database import DBQueryBuilder
from tic_tac_toe.internals.core.domains.dtos.filters import FilterOptions, Filters
from tic_tac_toe.internals.core.domains.filters.user import FilterUser
from tic_tac_toe.internals.core.domains.models.user import User as CoreUser
from tic_tac_toe.internals.core.exceptions.database import QueryError
from tic_tac_toe.internals.core.ports.repositories.user import UserRepositoryBase

if TYPE_CHECKING:
    from collections.abc import Mapping


class UserRepository(UserRepositoryBase):
    """User repository implementation utilizing SQLAlchemy."""

    __slots__ = ("_builder", "_session")

    def __init__(self: Self, session: AsyncSession, /) -> None:
        """Initialize the user repository."""
        self._builder = DBQueryBuilder[User.__class__]
        self._session = session

    async def create(self: Self, dto: CoreUser) -> CoreUser:
        """Create a new user."""
        query = self._builder.build_returning_insert(User, dto.to_dict())
        user: User | None = await self._session.scalar(query)

        if user is None:
            msg = "Failed to retrieve newly created user from database."
            raise QueryError(msg)

        return user.to_core()

    async def update(self: Self, dto: CoreUser, options: FilterUser) -> CoreUser:
        """Update an existing user."""
        filters = cast("Filters", options)
        query = self._builder.build_filtered_returning_update(
            User, filters, dto.to_dict()
        )
        user: User | None = await self._session.scalar(query)

        if user is None:
            msg = "Failed to retrieve updated user from database."
            raise QueryError(msg)

        return user.to_core()

    async def find_one(self: Self, options: FilterUser) -> CoreUser | None:
        """Find one user."""
        filters = FilterOptions(where=cast("Filters", options), limit=1)
        query = self._builder.build_filtered_select(User, filters)
        user: User | None = await self._session.scalar(query)
        return user.to_core() if user else None

    async def find_many(self: Self, options: FilterOptions) -> tuple[CoreUser, ...]:
        """Find many users."""
        query = self._builder.build_filtered_select(User, options)
        results = await self._session.scalars(query)
        return tuple(map(User.to_core, results.all()))

    async def soft_delete(self: Self, options: FilterUser) -> None:
        """Softly delete a user (set deleted_at)."""
        filters = cast("Filters", options)
        values: Mapping[str, Any] = {"deleted_at": datetime.now(UTC)}
        query = self._builder.build_filtered_update(User, filters, values)
        await self._session.execute(query)

    async def hard_delete(self: Self, options: FilterUser) -> None:
        """Delete a user permanently."""
        filters = cast("Filters", options)
        query = self._builder.build_filtered_delete(User, filters)
        await self._session.execute(query)
