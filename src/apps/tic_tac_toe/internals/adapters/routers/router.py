"""Entry point for all app routes, is the only one that is included in the main app."""

from http import HTTPMethod, HTTPStatus

from fastapi import APIRouter, FastAPI
from tic_tac_toe.internals.adapters.consts.openapi import OpenAPIPathTag
from tic_tac_toe.internals.adapters.dtos.health import HealthDto


def include_all_routers(app: FastAPI, path_prefix: str, /) -> None:
    """
    Include all routers in the main app.

    Args:
        app (FastAPI): FastAPI application.
        path_prefix (str): Application root path prefix.
    """
    router = APIRouter(prefix=path_prefix)

    router.add_api_route(
        "/health",
        check_health,
        methods=[HTTPMethod.GET],
        response_model=HealthDto,
        status_code=HTTPStatus.OK,
        tags=[OpenAPIPathTag.HEALTH],
        summary="Health check",
        description=(
            "Returns the health status of the application, "
            "indicating if it is running correctly."
        ),
    )

    app.include_router(router)


async def check_health() -> HealthDto:
    """
    Health check endpoint.

    Returns:
        HealthDto: Health check response.
    """
    return HealthDto(status="ok")
