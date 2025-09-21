"""Contains broker constants of the Tic Tac Toe application."""

from enum import IntEnum, StrEnum

from aio_pika.abc import MILLISECONDS


class MBQueueName(StrEnum):
    """Message broker constants."""

    EMAIL_VERIFY_QUEUE = "email.verify.queue"
    EMAIL_VERIFY_DEAD_LETTER_QUEUE = "email.verify.dead.letter.queue"


class MBRoutingKey(StrEnum):
    """Message broker routing keys."""

    EMAIL_VERIFY = "email.verify"
    EMAIL_VERIFY_DEAD_LETTER = "email.verify.dead.letter"


class MBExchangeName(StrEnum):
    """Message broker exchange types."""

    DIRECT_PUBLISHER = "direct.publisher"
    DEAD_LETTER_EXCHANGE = "dead.letter.exchange"


class MBQueueParams(StrEnum):
    """Message broker queue arguments."""

    X_DEAD_LETTER_ROUTING_KEY = "x-dead-letter-routing-key"
    X_DEAD_LETTER_EXCHANGE = "x-dead-letter-exchange"
    X_MAX_LENGTH_BYTES = "x-max-length-bytes"
    X_MESSAGE_TTL = "x-message-ttl"
    X_MAX_LENGTH = "x-max-length"
    X_OVERFLOW = "x-overflow"


class MBEmailArgs(IntEnum):
    """Message broker email arguments."""

    EMAIL_VERIFY_TTL = 5 * 60 * MILLISECONDS  # 5 minutes
    EMAIL_VERIFY_MAX_LENGTH = 10_000  # max 10 k messages
    EMAIL_VERIFY_MAX_LENGTH_BYTES = 50 * 1024 * 1024  # max 50 MiB
