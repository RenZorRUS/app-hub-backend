"""Contains the environment constans for the App Hub Backend."""

from enum import StrEnum


class EnvVariable(StrEnum):
    """Environment variables."""

    # Web Server
    APP_RECYCLE_WORKER_AFTER_REQUESTS = "APP_RECYCLE_WORKER_AFTER_REQUESTS"
    APP_MAX_CONCURRENT_CONNECTIONS = "APP_MAX_CONCURRENT_CONNECTIONS"
    APP_WORKER_PROCESSES = "APP_WORKER_PROCESSES"
    APP_PATH_PREFIX = "APP_PATH_PREFIX"
    APPS_TO_INCLUDE = "APPS_TO_INCLUDE"
    APP_VERSION = "APP_VERSION"
    APP_HOST = "APP_HOST"
    APP_PORT = "APP_PORT"
    APP_MODE = "APP_MODE"

    # OpenAPI Documentaion (optional)
    APP_TITLE = "APP_TITLE"
    APP_SUMMARY = "APP_SUMMARY"
    APP_DESCRIPTION = "APP_DESCRIPTION"
    OPENAPI_JSON_PATH = "OPENAPI_JSON_PATH"
    SWAGGER_UI_PATH = "SWAGGER_UI_PATH"
    REDOC_PATH = "REDOC_PATH"

    # Contact Information (optional)
    APP_CONTACT_NAME = "APP_CONTACT_NAME"
    APP_CONTACT_URL = "APP_CONTACT_URL"
    APP_CONTACT_EMAIL = "APP_CONTACT_EMAIL"

    # License Information (optional)
    APP_LICENSE_NAME = "APP_LICENSE_NAME"
    APP_LICENSE_URL = "APP_LICENSE_URL"

    # Logger
    LOG_LEVEL = "LOG_LEVEL"


class DefaultEnvValue(StrEnum):
    """Default environment variables."""

    # Web Server
    APP_RECYCLE_WORKER_AFTER_REQUESTS = "1000"
    APP_MAX_CONCURRENT_CONNECTIONS = "100"
    APP_WORKER_PROCESSES = "0"
    APP_PATH_PREFIX = "/api"
    APP_VERSION = "0.0.1"
    APP_HOST = "0.0.0.0"  # noqa: S104 # enable external access to service inside docker
    APPS_TO_INCLUDE = ""
    APP_PORT = "8081"
    APP_MODE = "dev"

    # OpenAPI Documentaion
    APP_TITLE = "Tic Tac Toe"
    APP_SUMMARY = "Tic Tac Toe REST API"
    APP_DESCRIPTION = "Create a new game, make moves, and play with different opponents."
    OPENAPI_JSON_PATH = "/openapi.json"
    SWAGGER_UI_PATH = "/docs"
    REDOC_PATH = "/redoc"

    # Logging
    LOG_LEVEL = "info"


class EnvFileName(StrEnum):
    """Environment file names."""

    PROD = ".env.prod"
    DEV = ".env.dev"
    TEST = ".env.test"
