"""Contains the SMTP configurations of the Tic Tac Toe application."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SMTPConfig:
    """Simple Mail Transfer Protocol (SMTP) configuration."""

    host: str
    port: int
    email: str
    password: str
    connection_pool_size: int
    email_templates_dir: str
