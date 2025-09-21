"""Contains the email publisher implementations of the Tic Tac Toe application."""

from typing import Self

from orjson import dumps as orjson_dumps
from tic_tac_toe.internals.adapters.configs.broker import AsyncRabbitMQ
from tic_tac_toe.internals.adapters.consts.broker import MBExchangeName, MBRoutingKey
from tic_tac_toe.internals.adapters.dtos.broker import MBPublishDTO
from tic_tac_toe.internals.core.domains.dtos.messages.email import MBEmailVerificationDTO
from tic_tac_toe.internals.core.ports.publishers.email import (
    EmailPublisherBase,
)


class RabbitMQEmailPublisher(EmailPublisherBase):
    """Email publisher implementation that uses RabbitMQ."""

    __slots__ = ("_client",)

    def __init__(self: Self, client: AsyncRabbitMQ, /) -> None:
        """Initialize email publisher."""
        self._client = client

    async def publish_email_verification_message(
        self: Self, dto: MBEmailVerificationDTO, /
    ) -> None:
        """Publish email verification message."""
        json_in_bytes = orjson_dumps(dto.to_dict())
        message = MBPublishDTO(
            json_in_bytes,
            MBExchangeName.DIRECT_PUBLISHER,
            MBEmailVerificationDTO.__name__,
            key=MBRoutingKey.EMAIL_VERIFY,
            message_id=dto.message_id,
        )
        await self._client.publish(message)
