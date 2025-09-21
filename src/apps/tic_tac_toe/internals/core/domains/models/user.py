"""Domain models related to users of the Tic Tac Toe application."""

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING, Any, Self

from tic_tac_toe.internals.core.domains.dtos.user import CoreUserDTO

if TYPE_CHECKING:
    from collections.abc import Mapping


@dataclass(frozen=True, slots=True)
class User:
    """User of the Tic Tac Toe application."""

    id: int
    email: str
    name: str
    password_hash: str
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    deleted_at: datetime | None = None
    last_login_at: datetime | None = None
    email_verified_at: datetime | None = None
    email_verification_token: str | None = None
    email_verification_sent_at: datetime | None = None
    password_reset_token: str | None = None
    password_reset_sent_at: datetime | None = None
    refresh_token_ids_to_revoke: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self: Self, /) -> dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)

    def to_core_dto(self: Self, /) -> CoreUserDTO:
        """Convert to core user DTO."""
        values: Mapping[str, Any] = self.to_dict()
        return CoreUserDTO(**values)
