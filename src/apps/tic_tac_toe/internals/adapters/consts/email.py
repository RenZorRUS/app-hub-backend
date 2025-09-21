"""Contains email constants of the Tic Tac Toe application."""

from enum import IntEnum, StrEnum


class EmailImportance(StrEnum):
    """Contains email importance constants."""

    HIGH = "high"
    NORMAL = "normal"
    LOW = "low"


class EmailPriority(StrEnum):
    """Contains email priority constants."""

    NORMAL = "normal"
    URGENT = "urgent"
    NON_URGENT = "non-urgent"


class EmailSensitivity(StrEnum):
    """Contains email sensitivity constants."""

    PERSONAL = "personal"
    PRIVATE = "private"
    COMPANY_CONFIDENTIAL = "company confidential"


class EmailHeader(StrEnum):
    """Contains email header constants."""

    # Internet Message Format (RFC 5322)
    FROM = "From"
    TO = "To"
    SUBJECT = "Subject"
    DATE = "Date"
    MESSAGE_ID = "Message-ID"
    KEYWORDS = "Keywords"
    COMMENT = "Comment"

    # Netnews Article Format (RFC 5536)
    SUMMARY = "Summary"

    # Recommendations for Automatic Responses to Electronic Mail (RFC 3834)
    AUTO_SUBMITTED = "Auto-Submitted"

    # Registration of Mail and MIME Header Fields (RFC 4021)
    CONTENT_LANGUAGE = "Content-Language"
    MIME_VERSION = "MIME-Version"
    IMPORTANCE = "Importance"
    PRIORITY = "Priority"
    SENSITIVITY = "Sensitivity"


class SMTPStatusCodeType(IntEnum):
    """SMTP status type constants."""

    SUCCESSFULLY_COMPLETED = 2
    NEED_ADDITIONAL_INFO = 3
    TEMPORARY_FAILURE = 4
    PERMANENT_FAILURE = 5
