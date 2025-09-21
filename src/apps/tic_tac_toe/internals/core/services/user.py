"""Contains user services implementations of the Tic Tac Toe application."""

from datetime import UTC, datetime
from typing import Self

from tic_tac_toe.internals.core.domains.dtos.messages.email import MBEmailVerificationDTO
from tic_tac_toe.internals.core.domains.dtos.user import CreatedUserDTO
from tic_tac_toe.internals.core.domains.models.user import User
from tic_tac_toe.internals.core.ports.publishers.email import EmailPublisherBase
from tic_tac_toe.internals.core.ports.repositories.user import UserRepositoryBase
from tic_tac_toe.internals.core.ports.services.crypto import CryptoServiceBase
from tic_tac_toe.internals.core.ports.services.token import TokenServiceBase
from tic_tac_toe.internals.core.ports.services.user import (
    CoreChangeUserDTO,
    UserServiceBase,
)
from tic_tac_toe.internals.core.ports.validators.user import UserValidatorBase


class UserService(UserServiceBase):
    """User service implementation."""

    __slots__ = (
        "_crypto_service",
        "_email_publisher",
        "_token_service",
        "_user_repository",
        "_user_validator",
    )

    def __init__(
        self: Self,
        user_validator: UserValidatorBase,
        user_repository: UserRepositoryBase,
        crypto_service: CryptoServiceBase,
        email_publisher: EmailPublisherBase,
        token_service: TokenServiceBase,
        /,
    ) -> None:
        """Initialize the user service."""
        self._user_validator = user_validator
        self._user_repository = user_repository
        self._crypto_service = crypto_service
        self._email_publisher = email_publisher
        self._token_service = token_service

    async def create_user(self: Self, dto: CoreChangeUserDTO) -> CreatedUserDTO:
        """Create a new user."""
        await self._user_validator.validate_new_user(dto)

        password_hash = self._crypto_service.hash_password(dto.password)
        email_verification_token = self._token_service.gen_email_verification_token(
            dto.email
        )

        user_to_create = User(
            None,  # type: ignore # SQLAlchemy will automatically generate the ID
            dto.name,
            dto.email,
            password_hash,
            email_verification_token=email_verification_token,
            email_verification_sent_at=datetime.now(UTC),
        )
        user = await self._user_repository.create(user_to_create)

        email_verification_message = MBEmailVerificationDTO(
            user.email, email_verification_token
        )
        await self._email_publisher.publish_email_verification_message(
            email_verification_message
        )

        user_id = str(user.id)

        return CreatedUserDTO(
            user=user.to_core_dto(),
            access_token=self._token_service.gen_access_token(user_id),
            refresh_token=self._token_service.gen_refresh_token(user_id),
        )
