"""Contains the broker configurations of the Tic Tac Toe application."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class MessageBrokerConfig:
    """Message broker configuration."""

    schema: str
    host: str
    port: int
    user: str
    password: str
    vhost: str
    connection_timeout_sec: int
    connection_pool_size: int
    channel_pool_size: int
    url: str
