"""Contains all Tic Tac Toe authentication routes with version 1."""

from fastapi import APIRouter
from tic_tac_toe.internals.adapters.consts.openapi import OpenAPIPathTag


def get_v1_auth_router() -> APIRouter:
    """Get router with all Tic Tac Toe authentication routes with version 1."""
    router = APIRouter(prefix="/auth", tags=[OpenAPIPathTag.AUTH])

    # TODO: Add authentication routes
    # router.add_api_route()

    return router
