"""Entry point for all Tic Tac Toe API routes with version 1."""

from fastapi import APIRouter
from tic_tac_toe.internals.adapters.consts.openapi import OpenAPIPathTag
from tic_tac_toe.internals.adapters.routers.v1.auth import get_v1_auth_router
from tic_tac_toe.internals.adapters.routers.v1.user import get_v1_users_router


def get_v1_router() -> APIRouter:
    """Get router with all Tic Tac Toe API routes with version 1."""
    router = APIRouter(prefix="/v1", tags=[OpenAPIPathTag.V1])
    user_router = get_v1_users_router()
    auth_router = get_v1_auth_router()

    router.include_router(user_router)
    router.include_router(auth_router)

    return router
