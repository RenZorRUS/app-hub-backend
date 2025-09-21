"""Contains the user database models of the Tic Tac Toe application."""

from datetime import datetime
from typing import Self

from sqlalchemy import String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.ext.mutable import MutableList
from sqlalchemy.orm import Mapped, mapped_column
from tic_tac_toe.internals.adapters.models.base import (
    ID,
    CreatedAt,
    DeletedAt,
    SqlModelBase,
    Str255,
    UpdatedAt,
)
from tic_tac_toe.internals.core.domains.models.user import User as CoreUser


class User(SqlModelBase):
    """Represents the SQLAlchemy user database model."""

    __tablename__ = "users"

    id: Mapped[ID]
    email: Mapped[Str255] = mapped_column(unique=True, nullable=False)
    name: Mapped[Str255] = mapped_column(unique=True, nullable=False)
    password_hash: Mapped[Str255] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[CreatedAt]
    updated_at: Mapped[UpdatedAt]
    deleted_at: Mapped[DeletedAt]
    last_login_at: Mapped[datetime | None]
    email_verified_at: Mapped[datetime | None]
    email_verification_token: Mapped[Str255 | None]
    email_verification_sent_at: Mapped[datetime | None]
    password_reset_token: Mapped[Str255 | None]
    password_reset_sent_at: Mapped[datetime | None]
    refresh_token_ids_to_revoke: Mapped[list[Str255]] = mapped_column(
        MutableList.as_mutable(ARRAY(String(255))), default=list[Str255]
    )

    def to_core(self: Self, /) -> CoreUser:
        """
        Convert to core user model.

        Returns:
            CoreUser: Core user model.
        """
        return CoreUser(
            id=self.id,
            email=self.email,
            name=self.name,
            password_hash=self.password_hash,
            is_active=self.is_active,
            created_at=self.created_at,
            updated_at=self.updated_at,
            deleted_at=self.deleted_at,
            last_login_at=self.last_login_at,
            email_verified_at=self.email_verified_at,
            email_verification_token=self.email_verification_token,
            email_verification_sent_at=self.email_verification_sent_at,
            password_reset_token=self.password_reset_token,
            password_reset_sent_at=self.password_reset_sent_at,
            refresh_token_ids_to_revoke=tuple(
                self.refresh_token_ids_to_revoke,
            ),
        )

    @staticmethod
    def from_core(core_user: CoreUser, /) -> "User":
        """
        Convert to core user model.

        Args:
            core_user (CoreUser): Core user model.

        Returns:
            User: SQLAlchemy user model.
        """
        return User(
            id=core_user.id,
            email=core_user.email,
            name=core_user.name,
            password_hash=core_user.password_hash,
            is_active=core_user.is_active,
            created_at=core_user.created_at,
            updated_at=core_user.updated_at,
            deleted_at=core_user.deleted_at,
            last_login_at=core_user.last_login_at,
            email_verified_at=core_user.email_verified_at,
            email_verification_token=core_user.email_verification_token,
            email_verification_sent_at=core_user.email_verification_sent_at,
            password_reset_token=core_user.password_reset_token,
            password_reset_sent_at=core_user.password_reset_sent_at,
            refresh_token_ids_to_revoke=core_user.refresh_token_ids_to_revoke,
        )
