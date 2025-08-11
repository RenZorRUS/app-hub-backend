"""DTOs used for Web Health endpoint."""

from typing import Literal, TypedDict


class HealthDto(TypedDict):
    """Health check response."""

    status: Literal["ok"]
