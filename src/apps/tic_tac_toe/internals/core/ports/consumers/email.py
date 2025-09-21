"""Contains the email consumer abstractions of the Tic Tac Toe application."""

from abc import ABC, abstractmethod
from typing import Self


class EmailConsumerBase(ABC):
    """Email consumer abstract class."""

    @abstractmethod
    async def consume_email_verification_messages(self: Self, /) -> None:
        """Consume email verification messages."""
