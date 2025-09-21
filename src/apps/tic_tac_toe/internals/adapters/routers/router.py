"""Entry point for all app routes, is the only one that is included in the main app."""

from http import HTTPMethod, HTTPStatus

from fastapi import APIRouter, FastAPI
from tic_tac_toe.internals.adapters.consts.openapi import OpenAPIPathTag
from tic_tac_toe.internals.adapters.dtos.health import HealthDTO
from tic_tac_toe.internals.adapters.routers.v1.router import get_v1_router


def include_all_routers(app: FastAPI, path_prefix: str, /) -> None:
    """
    Include all routers in the main app.

    Args:
        app (FastAPI): FastAPI application.
        path_prefix (str): Application root path prefix.
    """
    router = APIRouter(prefix=path_prefix)
    router_v1 = get_v1_router()

    router.add_api_route(
        "/health",
        check_health,
        methods=[HTTPMethod.GET],
        response_model=HealthDTO,
        status_code=HTTPStatus.OK,
        tags=[OpenAPIPathTag.HEALTH],
        summary="Health check",
        description=(
            "Returns the health status of the application, "
            "indicating if it is running correctly."
        ),
    )

    router.include_router(router_v1)

    app.include_router(router)


async def check_health() -> HealthDTO:
    """
    Health check endpoint.

    Returns:
        HealthDto: Health check response.
    """
    return HealthDTO(status="ok")
