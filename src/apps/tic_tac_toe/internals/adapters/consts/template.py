"""Contains template constants of the Tic Tac Toe application."""

from enum import StrEnum


class EmailTemplate(StrEnum):
    """Contains email template constants."""

    VERIFY_EMAIL = "emails/verify_email_message.html"
