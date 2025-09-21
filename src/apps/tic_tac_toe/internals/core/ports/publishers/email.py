"""Contains the email publisher abstractions of the Tic Tac Toe application."""

from abc import ABC, abstractmethod
from typing import Self

from tic_tac_toe.internals.core.domains.dtos.messages.email import MBEmailVerificationDTO


class EmailPublisherBase(ABC):
    """Email publisher abstract class."""

    @abstractmethod
    async def publish_email_verification_message(
        self: Self, dto: MBEmailVerificationDTO, /
    ) -> None:
        """
        Publish email verification message.

        Args:
            dto (EmailVerificationDTO): Email verification DTO.
        """
