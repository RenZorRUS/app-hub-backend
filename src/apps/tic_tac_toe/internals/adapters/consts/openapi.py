"""OpenAPI constants."""

from enum import StrEnum


class OpenAPIPathTag(StrEnum):
    """OpenAPI path tags."""

    # API Version Tags
    V1 = "v1"

    # Domain Tags
    AUTH = "auth"
    USERS = "users"
    HEALTH = "health"
