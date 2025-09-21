"""Contains the patterns for the Tic Tac Toe application."""

from collections.abc import MutableMapping
from typing import Any, ClassVar


class Singleton(type):
    """
    Metaclass for Singleton pattern.

    It ensures that only one instance of the class is created and all other instances \
    will be the same object.
    """

    _instances: ClassVar[MutableMapping[Any, Any]] = {}

    def __call__(cls, *args: Any, **kwargs: Any) -> Any:  # noqa: ANN401 # we don't know the arguments type
        """
        Ensure that only one class instance is created.

        All other instances will be the same object.
        """
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)

        return cls._instances[cls]
