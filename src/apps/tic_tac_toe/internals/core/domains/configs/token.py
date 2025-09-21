"""Contains the token configurations of the Tic Tac Toe application."""

from dataclasses import dataclass
from datetime import timedelta

from tic_tac_toe.internals.core.consts.key import KeyAlgorithm


@dataclass(frozen=True, slots=True)
class TokenConfig:
    """Token configuration."""

    algorithm: KeyAlgorithm
    refresh_expires_in: timedelta
    access_expires_in: timedelta
    private_key_content: str
    email_verification_token_expires_in: timedelta
    public_key_content: str | None = None
