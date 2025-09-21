"""Contains the message brokers configurations of the Tic Tac Toe application."""

from asyncio import AbstractEventLoop
from collections.abc import Awaitable, Callable
from functools import cache, wraps
from typing import Final, Literal, ParamSpec, Self, TypeVar, cast

from aio_pika import ExchangeType, RobustConnection, connect_robust
from aio_pika.abc import (
    MILLISECONDS,
    AbstractIncomingMessage,
    AbstractRobustChannel,
    AbstractRobustConnection,
)
from aio_pika.pool import Pool
from pamqp.commands import Basic
from tic_tac_toe.internals.adapters.consts.broker import (
    MBEmailArgs,
    MBExchangeName,
    MBQueueName,
    MBQueueParams,
    MBRoutingKey,
)
from tic_tac_toe.internals.adapters.consts.server import App
from tic_tac_toe.internals.adapters.dtos.broker import MBPublishDTO
from tic_tac_toe.internals.core.domains.configs.broker import MessageBrokerConfig
from tic_tac_toe.internals.core.exceptions.broker import PublishMessageError
from tic_tac_toe.internals.core.ports.loggers.log import LoggerBase
from tic_tac_toe.internals.utils.errors import raise_runtime_error

type MBClassResourceToCheck = Literal["connection_pool", "channel_pool", "logger"]
type MBResourceToCheck = Literal["exchange", "queue"]
type MBMessageHandler = Callable[[AbstractIncomingMessage], Awaitable[None]]

P = ParamSpec("P")
R = TypeVar("R")


def _handle_unknown_exc(func: Callable[P, Awaitable[R]], /) -> Callable[P, Awaitable[R]]:  # noqa: UP047
    """Return a wrapper that handles unknown exceptions."""

    @wraps(func)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            result = await func(*args, **kwargs)
        except RuntimeError as exc:
            if "Failed to perform a message broker operation." in exc.args[0]:
                raise

            msg = "Failed to perform a message broker operation."
            raise_runtime_error(msg, exc)
        except Exception as exc:  # noqa: BLE001
            msg = "Failed to perform a message broker operation."
            raise_runtime_error(msg, exc)
        else:
            return result

    return wrapper


class AsyncRabbitMQ:
    """RabbitMQ asynchronous message broker."""

    __slots__ = ("_channel_pool", "_connection_pool", "_logger")

    EXECUTION_TIME_LIMIT: Final = 5 * MILLISECONDS  # 5 seconds
    RETRY_PUBLISH_COUNT: Final = 3

    def __init__(
        self: Self,
        config: MessageBrokerConfig,
        loop: AbstractEventLoop,
        logger: LoggerBase,
        /,
    ) -> None:
        """Initialize the message broker instance."""
        self._logger = logger
        self._connection_pool: Pool[AbstractRobustConnection] = Pool(
            AsyncRabbitMQ._create_connection,
            config,
            loop,
            max_size=config.connection_pool_size,
            loop=loop,
        )
        self._channel_pool: Pool[AbstractRobustChannel] = Pool(
            AsyncRabbitMQ._create_channel,
            self._connection_pool,
            max_size=config.channel_pool_size,
            loop=loop,
        )

    @_handle_unknown_exc
    async def init_resources(self: Self, /) -> None:
        """Initialize the message broker resources."""
        async with self._channel_pool.acquire() as channel:
            await self._init_dead_letter_resources(channel)
            await self._init_email_resources(channel)
        self._logger.info("Message broker resources initialized.")

    @_handle_unknown_exc
    async def close(self: Self, /) -> None:
        """Close the message broker resources."""
        await self._channel_pool.close()
        await self._connection_pool.close()
        self._logger.info("Message broker resources closed successfully.")

    async def publish(
        self: Self,
        dto: MBPublishDTO,
        /,
        *,
        raise_exc_on_fail: bool = False,
    ) -> None:
        """
        Publish a message to a queue.

        Args:
            dto (MBPublishDTO): Message broker publish data transfer object (DTO).
            raise_exc_on_fail (bool, optional): Raise an exception in case of failure. \
                Defaults to `False`.
        """
        async with self._channel_pool.acquire() as channel:
            await self._publish_with_retry(
                dto, channel, raise_exc_on_fail=raise_exc_on_fail
            )

    async def consume(
        self: Self,
        queue_name: MBQueueName,
        handler: MBMessageHandler,
        /,
        *,
        raise_exc_on_fail: bool = False,
    ) -> None:
        """
        Consume messages from a queue.

        Args:
            queue_name (MBQueueName): Queue name to consume messages from.
            handler (MBMessageHandler): Message handler.
            raise_exc_on_fail (bool, optional): Raise an exception in case of failure. \
                Defaults to `False`.
        """
        async with self._channel_pool.acquire() as channel:
            await self._consume_messages(
                channel, queue_name, handler, raise_exc_on_fail=raise_exc_on_fail
            )

    async def _publish_with_retry(
        self: Self,
        dto: MBPublishDTO,
        channel: AbstractRobustChannel,
        /,
        *,
        raise_exc_on_fail: bool = False,
    ) -> None:
        """
        Publish a message to a queue with retry in case of failure.

        Args:
            dto (MBPublishDTO): Message broker publish data transfer object (DTO).
            channel (AbstractRobustChannel): Channel to publish the message.
            raise_exc_on_fail (bool, optional): Raise an exception in case of failure. \
                Defaults to `False`.
        """
        exchange = await channel.get_exchange(dto.exchange)
        message = dto.to_mb_dto()
        retry_attempt = 0

        while retry_attempt < self.RETRY_PUBLISH_COUNT:
            confirmation = await exchange.publish(
                message,
                routing_key=dto.key,  # type: ignore
                timeout=self.EXECUTION_TIME_LIMIT,
            )

            if confirmation is None or isinstance(confirmation, Basic.Ack):
                break

            msg = (
                f"Failed to publish message with type '{dto.type}' and "
                f"ID: '{dto.message_id}' to '{dto.exchange}' by key: '{dto.key}'. "
                f"Retry attempt: '{retry_attempt}' of '{self.RETRY_PUBLISH_COUNT}'."
            )
            self._logger.warning(msg)  # type: ignore # logger presence checked
            retry_attempt += 1

        if retry_attempt >= self.RETRY_PUBLISH_COUNT:
            msg = (
                f"Failed to publish message with type '{dto.type}' and "
                f"ID: '{dto.message_id}' to '{dto.exchange}' by key: '{dto.key}'."
            )
            self._logger.error(msg)  # type: ignore

            if raise_exc_on_fail:
                raise PublishMessageError(msg)

    async def _consume_messages(
        self: Self,
        channel: AbstractRobustChannel,
        queue_name: MBQueueName,
        handler: MBMessageHandler,
        /,
        *,
        raise_exc_on_fail: bool = False,
    ) -> None:
        """
        Consume messages from a queue.

        Args:
            channel (AbstractRobustChannel): Channel to consume messages from.
            queue_name (MBQueueName): Queue name to consume messages from.
            handler (MBMessageHandler): Message handler.
            raise_exc_on_fail (bool, optional): Raise an exception in case of failure. \
                Defaults to `False`.
        """
        queue = await channel.get_queue(queue_name)
        async with queue.iterator() as messsage_queue:
            async for message in messsage_queue:
                async with message.process():
                    await self._handle_consumed_message(
                        message, queue_name, handler, raise_exc_on_fail=raise_exc_on_fail
                    )

    async def _handle_consumed_message(
        self: Self,
        message: AbstractIncomingMessage,
        queue_name: MBQueueName,
        handler: MBMessageHandler,
        /,
        *,
        raise_exc_on_fail: bool = False,
    ) -> None:
        """
        Handle consumed message by the passed handler.

        Args:
            message (AbstractIncomingMessage): Message to handle.
            queue_name (MBQueueName): Queue name from which the message was consumed.
            handler (MBMessageHandler): Message handler.
            raise_exc_on_fail (bool, optional): Raise an exception in case of failure. \
                Defaults to `False`.
        """
        try:
            await handler(message)
        except Exception as exc:
            msg = (
                f"Failed to process message with type '{message.type}' and "
                f"ID: '{message.message_id}' from queue: '{queue_name}' "
                f"with key: '{message.routing_key}'."
            )

            self._logger.exception(msg, exc=exc)
            if raise_exc_on_fail:
                raise

    @_handle_unknown_exc
    async def _init_dead_letter_resources(
        self: Self, channel: AbstractRobustChannel, /
    ) -> None:
        """
        Initialize dead letter resources (exchanges and queues).

        Args:
            channel (AbstractRobustChannel): Channel to declare exchanges and queues.
        """
        dead_letter_exchange = await channel.declare_exchange(
            MBExchangeName.DEAD_LETTER_EXCHANGE,
            ExchangeType.DIRECT,
            timeout=self.EXECUTION_TIME_LIMIT,
            durable=True,
        )
        email_verify_dead_letter_queue = await channel.declare_queue(
            MBQueueName.EMAIL_VERIFY_DEAD_LETTER_QUEUE,
            timeout=self.EXECUTION_TIME_LIMIT,
            durable=True,
        )
        await email_verify_dead_letter_queue.bind(
            dead_letter_exchange,
            routing_key=MBRoutingKey.EMAIL_VERIFY_DEAD_LETTER,
            timeout=self.EXECUTION_TIME_LIMIT,
        )
        self._logger.info("Dead letter resources initialized.")

    @_handle_unknown_exc
    async def _init_email_resources(
        self: Self, channel: AbstractRobustChannel, /
    ) -> None:
        """Initialize resources for email sending."""
        exchange = await channel.declare_exchange(
            MBExchangeName.DIRECT_PUBLISHER,
            timeout=self.EXECUTION_TIME_LIMIT,
            type=ExchangeType.DIRECT,
            durable=True,
        )
        queue = await channel.declare_queue(
            MBQueueName.EMAIL_VERIFY_QUEUE,
            timeout=self.EXECUTION_TIME_LIMIT,
            durable=True,
            arguments={
                MBQueueParams.X_DEAD_LETTER_ROUTING_KEY: MBRoutingKey.EMAIL_VERIFY_DEAD_LETTER,  # noqa: E501
                MBQueueParams.X_MAX_LENGTH_BYTES: MBEmailArgs.EMAIL_VERIFY_MAX_LENGTH_BYTES,  # noqa: E501
                MBQueueParams.X_DEAD_LETTER_EXCHANGE: MBExchangeName.DEAD_LETTER_EXCHANGE,
                MBQueueParams.X_MAX_LENGTH: MBEmailArgs.EMAIL_VERIFY_MAX_LENGTH,
                MBQueueParams.X_MESSAGE_TTL: MBEmailArgs.EMAIL_VERIFY_TTL,
                MBQueueParams.X_OVERFLOW: "reject-publish",
            },
        )
        await queue.bind(
            exchange,
            routing_key=MBRoutingKey.EMAIL_VERIFY,
            timeout=self.EXECUTION_TIME_LIMIT,
        )
        self._logger.info("Email resources initialized.")

    @_handle_unknown_exc
    @staticmethod
    async def _create_channel(
        pool: Pool[AbstractRobustConnection], /
    ) -> AbstractRobustChannel:
        """
        Create a message broker channel.

        Args:
            pool (Pool[AbstractRobustConnection]): Connection pool used for \
                channel creation.

        Returns:
            AbstractRobustChannel: Message broker channel.
        """
        async with pool.acquire() as connection:
            channel = await connection.channel(
                publisher_confirms=True, on_return_raises=True
            )
            return cast("AbstractRobustChannel", channel)

    @_handle_unknown_exc
    @staticmethod
    async def _create_connection(
        config: MessageBrokerConfig, loop: AbstractEventLoop, /
    ) -> AbstractRobustConnection:
        """
        Get the message broker connection.

        Args:
            config (MessageBrokerConfig): Message broker configuration.
            loop (AbstractEventLoop): Event loop used by connection.

        Returns:
            AbstractRobustConnection: Message broker connection.
        """
        return await connect_robust(
            config.url,
            host=config.host,
            port=config.port,
            login=config.user,
            password=config.password,
            virtualhost=config.vhost,
            timeout=config.connection_timeout_sec,
            loop=loop,
            connection_class=RobustConnection,
            client_properties={
                "connection_name": App.NAME,
                "reconnect_interval": 5,
                "fail_fast": True,
            },
        )


@cache
def get_rabbit_mq(
    config: MessageBrokerConfig, loop: AbstractEventLoop, logger: LoggerBase, /
) -> AsyncRabbitMQ:
    """
    Get the message broker instance.

    Args:
        config (MessageBrokerConfig): Message broker configuration.
        loop (AbstractEventLoop): Event loop used by connection.
        logger (LoggerBase): Logger instance.

    Returns:
        AsyncRabbitMQ: Message broker instance.
    """
    return AsyncRabbitMQ(config, loop, logger)
