"""Database configuration."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DatabaseConfig:
    """Database configuration."""

    schema: str
    driver: str
    host: str
    port: int
    db_name: str
    user: str
    password: str
    url: str
    pool_size: int
    max_pool_overflow: int
    pool_recycle_sec: int
    pool_timeout_sec: int
