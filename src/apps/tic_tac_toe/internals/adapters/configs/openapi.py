"""Logic for OpenAPI configuration."""

from typing import Literal, TypedDict

from tic_tac_toe.internals.adapters.consts.openapi import OpenAPIPathTag

type ExternalDocs = dict[Literal["description", "url"], str]


class SwaggerUISyntaxHighlight(TypedDict):
    """Swagger UI syntax highlight parameters."""

    activated: bool
    theme: Literal[
        "agate", "arta", "monokai", "nord", "obsidian", "tomorrow-night", "idea"
    ]


class SwaggerUIParams(TypedDict):
    """Swagger UI parameters."""

    deepLinking: bool
    displayOperationId: bool
    defaultModelsExpandDepth: int
    displayRequestDuration: bool
    showExtensions: bool
    showCommonExtensions: bool
    syntaxHighlight: SwaggerUISyntaxHighlight
    tryItOutEnabled: bool
    requestSnippetsEnabled: bool
    withCredentials: bool
    persistAuthorization: bool


class TagMetadata(TypedDict, total=False):
    """OpenAPI tag metadata."""

    name: str
    description: str
    externalDocs: ExternalDocs | None


def get_tags_metadata() -> list[TagMetadata]:
    """Get OpenAPI tags metadata."""
    users_tag: TagMetadata = {
        "name": OpenAPIPathTag.USERS,
        "description": "User management operations",
    }
    health_tag: TagMetadata = {
        "name": OpenAPIPathTag.HEALTH,
        "description": "Performs a system health check",
    }

    return [users_tag, health_tag]


def get_swagger_ui_params() -> SwaggerUIParams:
    """Get Swagger UI parameters."""
    syntax_highlight = SwaggerUISyntaxHighlight(activated=True, theme="monokai")

    return SwaggerUIParams(
        deepLinking=True,
        displayOperationId=True,
        defaultModelsExpandDepth=1,
        displayRequestDuration=True,
        showExtensions=True,
        showCommonExtensions=True,
        syntaxHighlight=syntax_highlight,
        tryItOutEnabled=True,
        requestSnippetsEnabled=True,
        withCredentials=True,
        persistAuthorization=True,
    )
