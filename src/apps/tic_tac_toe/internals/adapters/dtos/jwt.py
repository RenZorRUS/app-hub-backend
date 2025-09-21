"""Contains JSON Web Token (JWT) data transfer objects (DTO) of the Tic Tac Toe app."""

from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any, Self
from uuid import UUID, uuid4

from tic_tac_toe.internals.adapters.consts.server import App


@dataclass(frozen=True, slots=True)
class JWTHeaders:
    """JWT token headers."""

    subject: str  # Principal (user, device, service) the token is about.
    issuer: str = App.NAME  # Who created the token.
    token_type: str = "JWT"  # noqa: S105 # Recommended for disambiguation.
    audience: str = App.NAME  # Intended recipients.
    expiration: timedelta | None = None  # Absolute end-of-life of the token.
    # Must not be accepted before this time.
    not_before: datetime = field(default_factory=lambda: datetime.now(UTC))
    # When the token was created.
    issued_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    # Token global unique identifier, enables revocation.
    jwt_id: UUID = field(default_factory=uuid4)

    def to_jwt_headers(self: Self, /) -> dict[str, Any]:
        """
        Convert JWT headers to the format required by `jwt` library.

        Returns:
            dict[str, Any]: JWT headers in the format required by `jwt` library.
        """
        expiration: int | None = None
        if self.expiration:
            expiration_datetime = self.issued_at + self.expiration
            expiration = int(expiration_datetime.timestamp())

        return {
            "iss": self.issuer,
            "sub": self.subject,
            "aud": self.audience,
            "exp": expiration,
            "nbf": int(self.not_before.timestamp()),
            "iat": int(self.issued_at.timestamp()),
            "jti": self.jwt_id.hex,
            "typ": self.token_type,
        }
