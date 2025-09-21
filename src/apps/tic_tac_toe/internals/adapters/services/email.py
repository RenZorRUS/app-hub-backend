"""Contains the email service implementations of the Tic Tac Toe application."""

from collections.abc import (
    Awaitable,
    Callable,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)
from copy import deepcopy as deep_copy
from datetime import UTC, datetime
from email.message import EmailMessage, Message
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import format_datetime
from email.utils import formataddr as format_address
from functools import cache, wraps
from typing import Final, NoReturn, ParamSpec, Self, TypeVar

from aiosmtplib import (
    SMTP,
    SMTPException,
)
from aiosmtplib.response import SMTPResponse
from jinja2 import (
    Environment as JinjaEnvironment,
)
from tic_tac_toe.internals.adapters.configs.smtp import create_default_context
from tic_tac_toe.internals.adapters.consts.data import Encoding
from tic_tac_toe.internals.adapters.consts.email import (
    EmailHeader,
    EmailImportance,
    EmailPriority,
    EmailSensitivity,
    SMTPStatusCodeType,
)
from tic_tac_toe.internals.adapters.consts.template import EmailTemplate
from tic_tac_toe.internals.core.domains.configs.app import AppConfig
from tic_tac_toe.internals.core.domains.configs.smtp import SMTPConfig
from tic_tac_toe.internals.core.domains.dtos.messages.email import MBEmailVerificationDTO
from tic_tac_toe.internals.core.ports.loggers.log import LoggerBase
from tic_tac_toe.internals.core.ports.services.email import EmailServiceBase
from tic_tac_toe.internals.utils.pool import AsyncPool, PoolInstanceBase

type EmailStatusCodeMsg = tuple[str, int, str]
type EmailResponses = Mapping[str, EmailStatusCodeMsg]
type RecipientsWithResponses = dict[str, SMTPResponse]
type AsyncSMTPResponse = tuple[RecipientsWithResponses, str]
type MessageToSend = EmailMessage | Message[str, str]
type MessageRecepients = str | Sequence[str] | None

P = ParamSpec("P")
R = TypeVar("R")


class AsyncSMTP(PoolInstanceBase, SMTP):
    """Asyncronous SMTP client."""

    async def close(self: Self, /) -> None:  # pyright: ignore[reportIncompatibleMethodOverride]
        """Gracefully close the asynchronous SMTP connection."""
        await self.quit()


class AIOSMTPEmailService(EmailServiceBase):
    """Email service implementation using `aiosmtplib`."""

    __slots__ = (
        "_app_email",
        "_app_name",
        "_connection_pool",
        "_email_verify_token_expires_in_days",
        "_jinja",
        "_logger",
    )

    CONNECTION_TIMEOUT_SEC: Final = 30

    def __init__(
        self: Self, config: AppConfig, jinja: JinjaEnvironment, logger: LoggerBase, /
    ) -> None:
        """Initialize email service."""
        self._logger = logger
        self._jinja = jinja
        self._app_name = config.title
        self._app_email = config.smtp.email
        self._email_verify_token_expires_in_days = (
            config.jwt.email_verification_token_expires_in.days
        )
        self._connection_pool: AsyncPool[AsyncSMTP] = AsyncPool(
            AIOSMTPEmailService._create_smtp_client,
            config.smtp,
            max_size=config.smtp.connection_pool_size,
        )

    async def send_email_verify_message(
        self: Self, dto: MBEmailVerificationDTO, /
    ) -> None:
        """Send email verification message."""
        template = self._jinja.get_template(EmailTemplate.VERIFY_EMAIL)
        html_content = await template.render_async(
            app_name=self._app_name,
            verification_url=dto.email_verification_token,
            days_to_expire=self._email_verify_token_expires_in_days,
        )

        message = self._build_html_message(
            f"Confirm your email address for {self._app_name}",
            f"Email verification message from {self._app_name}",
            dto.message_id,
            html_content,
            dto.email_to_verify,
            keywords=(
                "email-verify",
                "verification",
                "email-verification",
                "email-confirmation",
                self._app_name,
            ),
            sensitivity=EmailSensitivity.PRIVATE,
            importance=EmailImportance.HIGH,
            priority=EmailPriority.URGENT,
        )

        async with self._connection_pool.acquire() as connection:
            await connection.send_message(message)

    def _build_html_message(  # noqa: PLR0913
        self: Self,
        subject: str,
        summary: str,
        message_id: str,
        html_content: str,
        primary_recipient_email: str,
        /,
        *,
        comment: str | None = None,
        keywords: Sequence[str] | None = None,
        sensitivity: EmailSensitivity | None = None,
        importance: EmailImportance = EmailImportance.NORMAL,
        priority: EmailPriority = EmailPriority.NORMAL,
    ) -> MIMEMultipart:
        """
        Build email HTML message.

        Message headers documentation: https://www.iana.org/assignments/message-headers/message-headers.xhtml

        Args:
            subject (str): Email subject.
            summary (str): Email summary.
            message_id (str): Email message ID.
            html_content (str): Email HTML content.
            primary_recipient_email (str): Email primary recipient email.
            comment (str | None): Email comment.
            keywords (Sequence[str] | None): Email keywords.
            sensitivity (MessageSensitivity | None): Email sensitivity.
            importance (MessageImportance): Email importance.
            priority (MessagePriority): Email priority.

        Returns:
            MIMEMultipart: Email HTML message.
        """
        current_date = datetime.now(UTC)
        message = MIMEMultipart()

        message[EmailHeader.FROM] = format_address((self._app_name, self._app_email))
        message[EmailHeader.TO] = format_address((None, primary_recipient_email))
        message[EmailHeader.SUBJECT] = subject
        message[EmailHeader.DATE] = format_datetime(current_date)
        message[EmailHeader.MESSAGE_ID] = message_id
        message[EmailHeader.SUMMARY] = summary
        message[EmailHeader.AUTO_SUBMITTED] = "auto-generated"
        message[EmailHeader.CONTENT_LANGUAGE] = "en-US"
        message[EmailHeader.MIME_VERSION] = "1.0"
        message[EmailHeader.IMPORTANCE] = importance
        message[EmailHeader.PRIORITY] = priority
        message[EmailHeader.KEYWORDS] = (
            ", ".join(keywords)
            if keywords
            else f"auto-generated, email, {self._app_name}"
        )
        message[EmailHeader.COMMENT] = comment or (
            f"Message automatically generated by {self._app_name} team."
        )

        if sensitivity:
            message[EmailHeader.SENSITIVITY] = sensitivity

        html_text = MIMEText(html_content, "html", Encoding.UTF_8)
        message.attach(html_text)

        return message

    async def _send_message_with_retries(
        self: Self, message: MessageToSend, max_retries: int = 3, /
    ) -> EmailResponses:
        """
        Send email with retry logic for temporary failures.

        Args:
            message (MessageToSend): Message to send.
            max_retries (int): Maximum number of retries.

        Returns:
            EmailResponse: Email response.
        """
        recipients_to_retry: MutableSequence[str] = []
        email_responses: EmailResponses = {}

        for attempt in range(max_retries):
            if attempt > 0:
                msg = (
                    f"Attempt: '{attempt}' from: '{max_retries}' to send email message "
                    f"with ID: '{message[EmailHeader.MESSAGE_ID]}' "
                    f"to: '{message[EmailHeader.TO]}'."
                )
                self._logger.warning(msg)

            async with self._connection_pool.acquire() as connection:
                result = await (
                    self._retry_to_send_message(connection, message, recipients_to_retry)
                    if recipients_to_retry
                    else self._send_email_message(connection, message)
                )

            recipients_with_temp_failures: Sequence[str] = []

            self._handle_smtp_responses(
                message, result[0], email_responses, recipients_with_temp_failures
            )

            if not (recipients_to_retry := recipients_with_temp_failures):
                break

        # Mark any remaining temporary failures as permanent after retries
        for recipient in recipients_to_retry:
            email_responses[recipient] = ("retry_exhausted", 400, "Max retries exceeded")

        return email_responses

    def _handle_smtp_responses(
        self: Self,
        message: MessageToSend,
        responses: RecipientsWithResponses,
        results: MutableMapping[str, EmailStatusCodeMsg],
        recipients_to_retry: MutableSequence[str],
        /,
    ) -> None:
        for recipient, (status_code, status_message) in responses.items():
            status_code_type = status_code // 100

            if status_code_type == SMTPStatusCodeType.SUCCESSFULLY_COMPLETED:
                results[recipient] = ("success", status_code, status_message)
                msg = (
                    f"Email message with ID: '{message[EmailHeader.MESSAGE_ID]}' "
                    f"sent to: '{recipient}' successfully with "
                    f"status code: '{status_code}' and "
                    f"status message: '{status_message}'."
                )
                self._logger.info(msg)
            elif status_code_type == SMTPStatusCodeType.NEED_ADDITIONAL_INFO:
                recipients_to_retry.append(recipient)
                msg = (
                    f"Email message with ID: '{message[EmailHeader.MESSAGE_ID]}' "
                    f"failed to send to recipient: '{recipient}', with temporary "
                    f"failure, status code: '{status_code}', "
                    f"status message: '{status_message}'."
                )
                self._logger.warning(msg)
            else:
                results[recipient] = ("permanent_failure", status_code, status_message)
                msg = (
                    f"Email message with ID: '{message[EmailHeader.MESSAGE_ID]}' "
                    f"failed to send to recipient: '{recipient}' "
                    f"with permanent failure, status code: '{status_code}', "
                    f"status message: '{status_message}'."
                )
                self._logger.error(msg)

    async def _retry_to_send_message(
        self: Self,
        connection: AsyncSMTP,
        message: MessageToSend,
        retry_recipients: Sequence[str],
        /,
    ) -> AsyncSMTPResponse:
        """
        Retry to send message to failed recipients.

        Args:
            connection (AsyncSMTP): SMTP connection.
            message (MessageToSend): Message to send.
            retry_recipients (Sequence[str]): List of failed recipients.

        Returns:
            AsyncSMTPResponse: SMTP response and error message.
        """
        copied_msg = deep_copy(message)

        recipients_to_resend = ", ".join(retry_recipients)
        copied_msg.replace_header(EmailHeader.TO, recipients_to_resend)

        return await self._send_email_message(connection, copied_msg)

    async def _send_email_message(
        self: Self, connection: AsyncSMTP, message: MessageToSend, /
    ) -> AsyncSMTPResponse:
        """
        Send email message.

        Args:
            connection (AsyncSMTP): SMTP connection.
            message (MessageToSend): Message to send.

        Returns:
            AsyncSMTPResponse: SMTP response and error message.
        """
        send_email_message = self._handle_smtp_exceptions(connection.send_message)
        return await send_email_message(message, timeout=self.CONNECTION_TIMEOUT_SEC)

    async def _create_smtp_client(self: Self, config: SMTPConfig, /) -> AsyncSMTP:
        """
        Create asyncronous SMTP client.

        Args:
            config (SMTPConfig): SMTP configuration.

        Returns:
            AsyncSMTP: Asyncronous SMTP client.
        """
        client = AsyncSMTP(
            timeout=self.CONNECTION_TIMEOUT_SEC,
            tls_context=create_default_context(),
            password=config.password,
            username=config.email,
            hostname=config.host,
            port=config.port,
            start_tls=True,
        )

        # Start TLS connection and login automatically
        connect_smtp_client = self._handle_smtp_exceptions(client.connect)
        await connect_smtp_client()

        return client

    def _handle_smtp_exceptions(
        self: Self, func: Callable[P, Awaitable[R]], /
    ) -> Callable[P, Awaitable[R]]:
        """
        Return a wrapper that handles SMTP exceptions.

        Args:
            func (Callable[P, Awaitable[R]]): Function to wrap with exception handling.

        Returns:
            Callable[P, Awaitable[R]]: Wrapped function with exception handling.
        """

        @wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            try:
                response = await func(*args, **kwargs)
            except ValueError as error:
                self._raise_smtp_exception(error)
            except ConnectionError as error:
                self._raise_smtp_exception(error)
            except TimeoutError as error:
                self._raise_smtp_exception(error)
            except SMTPException as exc:
                self._raise_smtp_exception(exc)
            else:
                return response

        return wrapper

    def _raise_smtp_exception(
        self: Self, exc: Exception, message: MessageToSend | None = None, /
    ) -> NoReturn:
        """
        Raise SMTP exception.

        Args:
            message (MessageToSend): Message to send.
            exc (Exception): Exception to raise.
        """
        if message:
            msg = (
                "Failed to send email message with ID: "
                f"'{message[EmailHeader.MESSAGE_ID]}' "
                f"to recipients: '{message[EmailHeader.TO]}'."
            )
        else:
            msg = "SMTP client operation failed."

        msg_with_exc = f"{msg} {exc.__class__.__name__}: '{exc}'."
        self._logger.exception(msg_with_exc, exc=exc)
        raise exc


@cache
def get_aiosmtp_email_service(
    config: AppConfig, jinja: JinjaEnvironment, logger: LoggerBase, /
) -> AIOSMTPEmailService:
    """
    Get email service instance using asyncronous SMTP client.

    Args:
        config (AppConfig): Application configuration.
        jinja (JinjaEnvironment): Jinja environment.
        logger (LoggerBase): Logger instance.

    Returns:
        AIOSMTPEmailService: Email service instance.
    """
    return AIOSMTPEmailService(config, jinja, logger)
