"""DTOs used for Web Health endpoint."""

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True, slots=True)
class HealthDTO:
    """Health check response."""

    status: Literal["ok"]
