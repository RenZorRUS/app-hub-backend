"""Contains database models (entities) of the Tic Tac Toe application."""

from tic_tac_toe.internals.adapters.models.base import SqlModelBase
from tic_tac_toe.internals.adapters.models.user import User

__all__ = [
    "SqlModelBase",
    "User",
]
