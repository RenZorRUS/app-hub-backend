"""Contains the token services abstractions of the Tic Tac Toe application."""

from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Any, Self

type TokenPayload = Mapping[str, Any]


class TokenServiceBase(ABC):
    """Token generation service abstract class."""

    @abstractmethod
    def gen_access_token(
        self: Self, subject: str, /, payload: TokenPayload | None = None
    ) -> str:
        """
        Generate access token.

        The access token is used to authenticate and authorize the user \
            to access protected resources.

        Args:
            subject (str): Token subject, principal (user, device) the token is about.
            payload (TokenPayload | None): Token payload.

        Returns:
            str: Access token.
        """
        raise NotImplementedError

    @abstractmethod
    def gen_refresh_token(
        self: Self, subject: str, /, payload: TokenPayload | None = None
    ) -> str:
        """
        Generate refresh token.

        The refresh token is used to refresh the access token when it expires.

        Args:
            subject (str): Token subject, principal (user, device) the token is about.
            payload (TokenPayload | None): Token payload.

        Returns:
            str: Refresh token.
        """
        raise NotImplementedError

    @abstractmethod
    def decode_access_token(
        self: Self, token: str | bytes, subject: str | None = None, /
    ) -> TokenPayload:
        """
        Decode access token and return its payload.

        Args:
            token (str | bytes): Token to decode.
            subject (str | None): Token subject to verify, \
                principal (user, device) the token is about.

        Returns:
            TokenPayload: Token payload.
        """
        raise NotImplementedError

    @abstractmethod
    def decode_refresh_token(
        self: Self, token: str | bytes, subject: str | None = None, /
    ) -> TokenPayload:
        """
        Decode refresh token and return its payload.

        Args:
            token (str | bytes): Token to decode.
            subject (str | None): Token subject to verify, \
                principal (user, device) the token is about.

        Returns:
            TokenPayload: Token payload.
        """
        raise NotImplementedError

    @abstractmethod
    def gen_email_verification_token(self: Self, email_to_verify: str, /) -> str:
        """
        Generate email verification token.

        Args:
            email_to_verify (str): Email to verify.

        Returns:
            str: Encoded token.
        """
        raise NotImplementedError
