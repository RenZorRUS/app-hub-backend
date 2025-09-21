"""Contains the message broker DTOs related to emails of the Tic Tac Toe app."""

from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, field, fields
from typing import Any, Self
from uuid import uuid4


@dataclass(frozen=True, slots=True)
class MBEmailVerificationDTO:
    """Message broker data transfer object (DTO) for email verification."""

    email_to_verify: str
    email_verification_token: str
    message_id: str = field(default_factory=lambda: uuid4().hex)

    def to_dict(self: Self, /) -> dict[str, str]:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls: type[Self], data: Mapping[str, Any], /) -> Self:
        """Convert from dictionary."""
        error_msgs: Sequence[str] = tuple(
            f"Missing required field '{field.name}' to build MBEmailVerificationDTO."
            for field in fields(cls)
            if field.name not in data
        )

        if error_msgs:
            errors: Sequence[KeyError] = tuple(map(KeyError, error_msgs))
            msg = "MBEmailVerificationDTO creation failed due to missing required fields."
            raise ExceptionGroup(msg, errors)

        return cls(
            email_to_verify=data["email_to_verify"],
            email_verification_token=data["email_verification_token"],
            message_id=data["message_id"],
        )
