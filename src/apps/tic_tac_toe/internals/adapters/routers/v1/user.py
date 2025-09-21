"""Contains all Tic Tac Toe user routes with version 1."""

from http import HTTPMethod, HTTPStatus

from fastapi import APIRouter
from tic_tac_toe.internals.adapters.consts.openapi import OpenAPIPathTag
from tic_tac_toe.internals.adapters.controllers.user import UserController
from tic_tac_toe.internals.core.domains.dtos.user import CreatedUserDTO


def get_v1_users_router() -> APIRouter:
    """Get router with all Tic Tac Toe user routes with version 1."""
    router = APIRouter(prefix="/users", tags=[OpenAPIPathTag.USERS])

    router.add_api_route(
        "/",
        UserController.create_user,
        response_model=CreatedUserDTO,
        status_code=HTTPStatus.OK,
        summary="Create user",
        description="Create a new user.",
        response_description="User created successfully.",
        methods=[HTTPMethod.POST],
    )

    # TODO: Add user routes

    return router
