"""Contains the token services implementations of the Tic Tac Toe application."""

from datetime import timedelta
from typing import Any, Final, Self, cast

from jwt import DecodeError, PyJWTError
from jwt import decode as decode_jwt
from jwt import encode as encode_jwt
from tic_tac_toe.internals.adapters.consts.server import App
from tic_tac_toe.internals.adapters.consts.token import TokenType
from tic_tac_toe.internals.adapters.dtos.jwt import JWTHeaders
from tic_tac_toe.internals.core.consts.key import KeyAlgorithm
from tic_tac_toe.internals.core.domains.configs.token import TokenConfig
from tic_tac_toe.internals.core.exceptions.token import TokenTypeMismatchError
from tic_tac_toe.internals.core.ports.loggers.log import LoggerBase
from tic_tac_toe.internals.core.ports.services.token import TokenPayload, TokenServiceBase


class JWTService(TokenServiceBase):
    """JSON Web Token (JWT) generation service implementation."""

    __slots__ = (
        "_access_token_expires_in",
        "_algorithm",
        "_email_verification_token_expires_in",
        "_logger",
        "_private_key",
        "_public_key",
        "_refresh_expires_in",
    )

    TOKEN_EXPIRATION_LEEWAY: Final = timedelta(seconds=15)
    TOKEN_TYPE_FIELD: Final = "jwt_token_type"  # noqa: S105
    JWT_DECODE_OPTIONS: Final = {
        "verify_signature": True,
        "require": ("iss", "sub", "aud", "nbf", "iat", "jti", "typ"),
    }

    def __init__(self: Self, config: TokenConfig, logger: LoggerBase, /) -> None:
        """Initialize the token service instance."""
        self._public_key = self._get_public_key(config)
        self._private_key = config.private_key_content
        self._algorithm = config.algorithm
        self._access_token_expires_in = config.access_expires_in
        self._refresh_expires_in = config.refresh_expires_in
        self._email_verification_token_expires_in = (
            config.email_verification_token_expires_in
        )
        self._logger = logger

    def gen_access_token(
        self: Self, subject: str, /, payload: TokenPayload | None = None
    ) -> str:
        """Generate access token."""
        shallow_payload = dict(payload) if payload else {}
        shallow_payload[self.TOKEN_TYPE_FIELD] = TokenType.ACCESS

        return self._encode(
            subject,
            shallow_payload,
            expiration=self._access_token_expires_in,
        )

    def gen_refresh_token(
        self: Self, subject: str, /, payload: TokenPayload | None = None
    ) -> str:
        """Generate refresh token."""
        shallow_payload = dict(payload) if payload else {}
        shallow_payload[self.TOKEN_TYPE_FIELD] = TokenType.REFRESH

        return self._encode(
            subject,
            shallow_payload,
            expiration=self._refresh_expires_in,
        )

    def _encode(
        self: Self,
        subject: str,
        payload: dict[str, Any],
        /,
        expiration: timedelta | None = None,
    ) -> str:
        """
        Encode token.

        Args:
            subject (str): Token subject, principal (user, device) the token is about.
            payload (dict[str, Any]): Token payload.
            expiration (timedelta | None): Token expiration time.

        Returns:
            str: Encoded token.
        """
        headers = JWTHeaders(subject, expiration=expiration)

        return encode_jwt(
            payload,
            self._private_key,
            algorithm=self._algorithm,
            headers=headers.to_jwt_headers(),
        )

    def decode_access_token(
        self: Self, token: str | bytes, subject: str | None = None, /
    ) -> TokenPayload:
        """Decode access token and return its payload."""
        return self._decode(token, subject, TokenType.ACCESS)

    def decode_refresh_token(
        self: Self, token: str | bytes, subject: str | None = None
    ) -> TokenPayload:
        """Decode refresh token and return its payload."""
        return self._decode(token, subject, TokenType.REFRESH)

    def _decode(
        self: Self,
        token: str | bytes,
        subject: str | None = None,
        token_type: TokenType | None = None,
        /,
    ) -> TokenPayload:
        """
        Decode token and return its payload.

        Args:
            token (str | bytes): Token to decode.
            subject (str | None): Token subject to verify, \
                principal (user, device) the token is about.
            token_type (TokenType | None): Token type to verify.

        Returns:
            TokenPayload: Token payload.
        """
        try:
            payload: TokenPayload = decode_jwt(
                token,
                self._public_key,
                algorithms=(self._algorithm,),
                leeway=self.TOKEN_EXPIRATION_LEEWAY,
                options=self.JWT_DECODE_OPTIONS,
                audience=App.NAME,
                subject=subject,
                issuer=App.NAME,
            )
        except DecodeError as error:
            msg = "Failed to decode JWT token. Validation failed."
            self._logger.exception(msg, exc=error)
            raise
        except PyJWTError as error:
            msg = "Failed to decode JWT token."
            self._logger.exception(msg, exc=error)
            raise
        else:
            if token_type and payload.get(self.TOKEN_TYPE_FIELD, None) != token_type:
                msg = (
                    f"Token type mismatch. Expected: '{token_type.value.lower()}' token."
                )
                raise TokenTypeMismatchError(msg)

            return payload

    def gen_email_verification_token(self: Self, email_to_verify: str, /) -> str:
        """Generate email verification token."""
        empty_payload: dict[str, Any] = {}

        return self._encode(
            email_to_verify,
            empty_payload,
            expiration=self._email_verification_token_expires_in,
        )

    @staticmethod
    def _get_public_key(config: TokenConfig, /) -> str:
        """
        Get public key content from the configuration.

        Args:
            config (TokenConfig): Token configuration.

        Returns:
            str: Public key content.
        """
        is_algorithm_symmetric = (
            config.algorithm in KeyAlgorithm.get_symmetric_algorithms()
        )

        if not is_algorithm_symmetric and not config.public_key_content:
            msg = "Public key content is required for asymmetric algorithms."
            raise ValueError(msg)

        return (
            config.private_key_content
            if is_algorithm_symmetric
            else cast("str", config.public_key_content)
        )
