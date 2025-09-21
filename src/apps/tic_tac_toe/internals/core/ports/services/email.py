"""Contains the email services abstractions of the Tic Tac Toe application."""

from abc import ABC, abstractmethod
from typing import Self

from tic_tac_toe.internals.core.domains.dtos.messages.email import MBEmailVerificationDTO


class EmailServiceBase(ABC):
    """Email service abstract class."""

    @abstractmethod
    async def send_email_verify_message(
        self: Self, dto: MBEmailVerificationDTO, /
    ) -> None:
        """
        Send email verification message.

        Args:
            dto (EmailVerificationDTO): Email verification DTO.
        """
