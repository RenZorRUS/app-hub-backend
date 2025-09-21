"""Contains the crypto services implementations of the Tic Tac Toe application."""

from typing import Self

from argon2 import Parameters, PasswordHasher
from tic_tac_toe.internals.adapters.consts.data import Encoding
from tic_tac_toe.internals.core.ports.services.crypto import CryptoServiceBase


class Argon2CryptoService(CryptoServiceBase):
    """Crypto service implementation."""

    __slots__ = ("_hasher",)

    def __init__(
        self: Self, params: Parameters, encoding: str = Encoding.UTF_8, /
    ) -> None:
        """Initialize the crypto service."""
        self._hasher = PasswordHasher(
            time_cost=params.time_cost,
            memory_cost=params.memory_cost,
            parallelism=params.parallelism,
            hash_len=params.hash_len,
            salt_len=params.salt_len,
            encoding=encoding,
            type=params.type,
        )

    def hash_password(self: Self, password: str, /) -> str:
        """Hash the given password using a secure hashing algorithm."""
        return self._hasher.hash(password)

    def check_password(self: Self, password: str, hashed_password: str, /) -> bool:
        """Check if the given password matches the hashed password."""
        return self._hasher.verify(hashed_password, password)

    def check_needs_rehash(self: Self, hashed_password: str, /) -> bool:
        """Check if the given hashed password needs to be rehashed."""
        return self._hasher.check_needs_rehash(hashed_password)
