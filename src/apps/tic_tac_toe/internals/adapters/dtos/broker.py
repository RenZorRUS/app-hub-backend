"""Contains the broker data transfer objects (DTOs) of the Tic Tac Toe application."""

from dataclasses import dataclass, field
from typing import Self
from uuid import uuid4

from aio_pika import DeliveryMode, Message
from tic_tac_toe.internals.adapters.consts.broker import MBExchangeName, MBRoutingKey
from tic_tac_toe.internals.adapters.consts.data import Encoding
from tic_tac_toe.internals.adapters.consts.server import App


@dataclass(frozen=True, slots=True)
class MBPublishDTO:
    """Message broker publish data transfer object (DTO)."""

    data: bytes
    exchange: MBExchangeName
    type: str
    message_id: str = field(default_factory=lambda: uuid4().hex)
    content_type: str = "application/json"
    content_encoding: str = Encoding.UTF_8
    key: MBRoutingKey | None = None
    expiration: int | None = None
    app_id: str = App.NAME
    priority: int = 5  # 1-10, leave 5 for normal traffic

    def to_mb_dto(self: Self, mode: DeliveryMode = DeliveryMode.PERSISTENT, /) -> Message:
        """
        Convert to message broker data transfer object (DTO).

        Args:
            mode (DeliveryMode, optional): Message delivery mode. \
                Defaults to `DeliveryMode.PERSISTENT`.

        Returns:
            Message: Message broker data transfer object (DTO).
        """
        return Message(
            self.data,
            delivery_mode=mode,
            message_id=self.message_id,
            content_type=self.content_type,
            content_encoding=self.content_encoding,
            expiration=self.expiration,
            type=self.type,
            app_id=self.app_id,
            priority=self.priority,
        )
