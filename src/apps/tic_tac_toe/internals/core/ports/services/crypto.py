"""Contains the crypto services abstractions of the Tic Tac Toe application."""

from abc import ABC, abstractmethod
from typing import Self


class CryptoServiceBase(ABC):
    """Crypto services abstract class."""

    @abstractmethod
    def hash_password(self: Self, password: str, /) -> str:
        """
        Hash the given password using a secure hashing algorithm.

        Args:
            password (str): Password to hash.

        Returns:
            str: Hashed password.
        """
        raise NotImplementedError

    @abstractmethod
    def check_password(self: Self, password: str, hashed_password: str, /) -> bool:
        """
        Check if the given password matches the hashed password.

        Args:
            password (str): Password to check.
            hashed_password (str): Hashed password to compare.

        Returns:
            bool: True if the passwords match, False otherwise.
        """
        raise NotImplementedError

    @abstractmethod
    def check_needs_rehash(self: Self, hashed_password: str, /) -> bool:
        """
        Check if the given hashed password needs to be rehashed.

        Args:
            hashed_password (str): Hashed password to check.

        Returns:
            bool: True if the hashed password needs to be rehashed, False otherwise.
        """
        raise NotImplementedError
