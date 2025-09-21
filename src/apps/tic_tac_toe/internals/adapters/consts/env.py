"""Environment constants."""

from enum import StrEnum


class EnvVariable(StrEnum):
    """Environment variables."""

    # Web Server
    APP_RECYCLE_WORKER_AFTER_REQUESTS = "APP_RECYCLE_WORKER_AFTER_REQUESTS"
    APP_MAX_CONCURRENT_CONNECTIONS = "APP_MAX_CONCURRENT_CONNECTIONS"
    APP_WORKER_PROCESSES = "APP_WORKER_PROCESSES"
    APP_PATH_PREFIX = "APP_PATH_PREFIX"
    APP_VERSION = "APP_VERSION"
    APP_HOST = "APP_HOST"
    APP_PORT = "APP_PORT"
    APP_MODE = "APP_MODE"

    # Database configuration
    DB_SCHEMA = "DB_SCHEMA"
    DB_DRIVER = "DB_DRIVER"
    DB_HOST = "DB_HOST"
    DB_PORT = "DB_PORT"
    DB_NAME = "DB_NAME"
    DB_USER = "DB_USER"
    DB_PASSWORD = "DB_PASSWORD"  # noqa: S105
    DB_URL = "DB_URL"
    DB_MAX_POOL_OVERFLOW = "DB_MAX_POOL_OVERFLOW"
    DB_POOL_SIZE = "DB_POOL_SIZE"
    DB_POOL_RECYCLE_SEC = "DB_POOL_RECYCLE_SEC"
    DB_POOL_TIMEOUT_SEC = "DB_POOL_TIMEOUT_SEC"

    # Message Broker
    MB_SCHEMA = "MB_SCHEMA"
    MB_HOST = "MB_HOST"
    MB_PORT = "MB_PORT"
    MB_USER = "MB_USER"
    MB_PASSWORD = "MB_PASSWORD"  # noqa: S105
    MB_VIRTUAL_HOST = "MB_VIRTUAL_HOST"
    MB_CONNECTION_TIMEOUT_SEC = "MB_CONNECTION_TIMEOUT_SEC"
    MB_CONNECTION_POOL_SIZE = "MB_CONNECTION_POOL_SIZE"
    MB_CHANNEL_POOL_SIZE = "MB_CHANNEL_POOL_SIZE"
    MB_URL = "MB_URL"

    # SMTP Server
    SMTP_HOST = "SMTP_HOST"
    SMTP_PORT = "SMTP_PORT"
    SMTP_EMAIL = "SMTP_EMAIL"
    SMTP_PASSWORD = "SMTP_PASSWORD"  # noqa: S105
    EMAIL_TEMPLATES_DIR = "EMAIL_TEMPLATES_DIR"
    SMTP_CONNECTION_POOL_SIZE = "SMTP_CONNECTION_POOL_SIZE"

    # JWT Token Generation
    JWT_KEY_SIGNING_ALGORITHM = "JWT_KEY_SIGNING_ALGORITHM"
    JWT_PRIVATE_KEY_NAME = "JWT_PRIVATE_KEY_NAME"
    JWT_PUBLIC_KEY_NAME = "JWT_PUBLIC_KEY_NAME"
    REFRESH_JWT_EXPIRES_IN = "REFRESH_JWT_EXPIRES_IN"
    ACCESS_JWT_EXPIRES_IN = "ACCESS_JWT_EXPIRES_IN"
    EMAIL_VERIFICATION_TOKEN_EXPIRES_IN = "EMAIL_VERIFICATION_TOKEN_EXPIRES_IN"  # noqa: S105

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
    APP_PORT = "8080"
    APP_MODE = "dev"

    # Database Configuration
    DB_SCHEMA = "postgresql"
    DB_DRIVER = "asyncpg"
    DB_HOST = "0.0.0.0"  # noqa: S104
    DB_PORT = "5432"
    DB_NAME = "postgres"
    DB_USER = "postgres"
    DB_PASSWORD = "postgres"  # noqa: S105 # default value for local development
    DB_URL_TEMPLATE = (
        "{DB_SCHEMA}+{DB_DRIVER}://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
    DB_POOL_SIZE = "0"
    DB_MAX_POOL_OVERFLOW = "0"
    DB_POOL_RECYCLE_SEC = "3600"
    DB_POOL_TIMEOUT_SEC = "30"

    # Message Broker Configuration
    MB_SCHEMA = "amqp"
    MB_HOST = "0.0.0.0"  # noqa: S104
    MB_PORT = "5672"
    MB_USER = "guest"
    MB_PASSWORD = "guest"  # noqa: S105 # default value for local development
    MB_VIRTUAL_HOST = "tic_tac_toe"
    MB_CONNECTION_TIMEOUT_SEC = "30"
    MB_CONNECTION_POOL_SIZE = "1"
    MB_CHANNEL_POOL_SIZE = "2"
    MB_URL_TEMPLATE = (
        "{MB_SCHEMA}://{MB_USER}:{MB_PASSWORD}@{MB_HOST}:{MB_PORT}/{MB_VIRTUAL_HOST}"
    )

    # SMTP Server
    SMTP_HOST = "smtp.gmail.com"
    SMTP_PORT = "587"
    SMTP_EMAIL = "1hZ3k@example.com"
    SMTP_PASSWORD = "secret"  # noqa: S105 # default value for local development
    SMTP_CONNECTION_POOL_SIZE = "1"
    EMAIL_TEMPLATES_DIR = "internals/adapters/templates"

    # JWT Token Generation
    JWT_KEY_SIGNING_ALGORITHM = "EdDSA"
    JWT_PRIVATE_KEY_NAME = "private.key"
    JWT_PUBLIC_KEY_NAME = "public.key"
    REFRESH_JWT_EXPIRES_IN = "7d"
    ACCESS_JWT_EXPIRES_IN = "15m"
    EMAIL_VERIFICATION_TOKEN_EXPIRES_IN = "1d"  # noqa: S105

    # OpenAPI Documentaion
    APP_TITLE = "Tic Tac Toe"
    APP_SUMMARY = "Tic Tac Toe REST API"
    APP_DESCRIPTION = (
        "A platform allowing incremental addition of "
        "RESTful Python web services as distinct applications"
    )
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
