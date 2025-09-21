"""Contains the SMTP configurations of the Tic Tac Toe application."""

from ssl import create_default_context

from aiosmtplib import SMTP as AsyncSMTP  # noqa: N811 its a class name, not a constant
from tic_tac_toe.internals.core.domains.configs.smtp import SMTPConfig
from tic_tac_toe.internals.core.ports.loggers.log import LoggerBase
from tic_tac_toe.internals.utils.errors import raise_runtime_error


async def check_smtp_connection(config: SMTPConfig, logger: LoggerBase, /) -> None:
    """
    Check SMTP connection.

    Args:
        config (SMTPConfig): SMTP configuration.
        logger (LoggerBase): Logger instance.
    """
    client = AsyncSMTP(
        tls_context=create_default_context(),
        password=config.password,
        username=config.email,
        hostname=config.host,
        port=config.port,
        start_tls=True,
        timeout=30,
    )

    try:
        await client.connect()
        logger.info("Client connected to the SMTP server successfully.")
    except Exception as exc:
        msg = "Failed to connect to SMTP server."
        logger.exception(msg, exc=exc)
        raise_runtime_error(msg, exc)
    finally:
        if client.is_connected:
            await client.quit()
