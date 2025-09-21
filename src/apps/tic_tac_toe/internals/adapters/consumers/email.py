"""Contains the email message borker consumer implementations of the Tic Tac Toe app."""

from typing import TYPE_CHECKING, Self

from aio_pika.abc import AbstractIncomingMessage
from orjson import loads as orjson_loads
from tic_tac_toe.internals.adapters.configs.broker import AsyncRabbitMQ
from tic_tac_toe.internals.adapters.consts.broker import MBQueueName
from tic_tac_toe.internals.core.domains.dtos.messages.email import MBEmailVerificationDTO
from tic_tac_toe.internals.core.ports.consumers.email import EmailConsumerBase
from tic_tac_toe.internals.core.ports.services.email import EmailServiceBase

if TYPE_CHECKING:
    from collections.abc import Mapping


class RabbitMQEmailConsumer(EmailConsumerBase):
    """Email consumer implementation that uses RabbitMQ."""

    __slots__ = ("_client", "_email_service")

    def __init__(
        self: Self, client: AsyncRabbitMQ, email_service: EmailServiceBase, /
    ) -> None:
        """Initialize email publisher."""
        self._email_service = email_service
        self._client = client

    async def consume_email_verification_messages(self: Self, /) -> None:
        """Consume email verification messages."""
        await self._client.consume(
            MBQueueName.EMAIL_VERIFY_QUEUE, self._handle_email_verify_message
        )

    async def _handle_email_verify_message(
        self: Self, message: AbstractIncomingMessage, /
    ) -> None:
        """Handle email verification message."""
        if message.type != MBEmailVerificationDTO.__name__:
            return

        message_content: Mapping[str, str] = orjson_loads(message.body)
        dto = MBEmailVerificationDTO.from_dict(message_content)

        await self._email_service.send_email_verify_message(dto)
