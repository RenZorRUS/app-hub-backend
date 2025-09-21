"""Logic for loading app configuration from environment files and variables."""

from os import cpu_count
from os import getenv as get_env_value
from typing import cast

from dotenv import dotenv_values as get_env_config
from tic_tac_toe.internals.adapters.configs.log import map_to_log_level
from tic_tac_toe.internals.adapters.configs.url import build_url_by_template
from tic_tac_toe.internals.adapters.consts.env import (
    DefaultEnvValue,
    EnvFileName,
    EnvVariable,
)
from tic_tac_toe.internals.adapters.consts.server import WebServer
from tic_tac_toe.internals.core.consts.app import AppMode
from tic_tac_toe.internals.core.domains.configs.app import (
    AppConfig,
    AppContact,
    AppLicense,
    EnvConfig,
)
from tic_tac_toe.internals.core.domains.configs.broker import MessageBrokerConfig
from tic_tac_toe.internals.core.domains.configs.database import DatabaseConfig
from tic_tac_toe.internals.core.domains.configs.smtp import SMTPConfig
from tic_tac_toe.internals.core.domains.configs.token import TokenConfig
from tic_tac_toe.internals.utils.file import (
    get_cwd_posix_path,
    map_to_absolute_path,
)
from tic_tac_toe.internals.utils.key import (
    read_or_create_key_pair,
)
from tic_tac_toe.internals.utils.mapper import (
    map_to_positive_int,
    map_to_token_signing_algorithm,
)
from tic_tac_toe.internals.utils.time import parse_to_timedelta


def get_app_mode() -> AppMode:
    """
    Get application mode.

    Returns:
        AppMode: Application mode.
    """
    mode = get_env_value(EnvVariable.APP_MODE, DefaultEnvValue.APP_MODE)

    match mode.lower():
        case "prod" | "production":
            return AppMode.PROD
        case "dev" | "development":
            return AppMode.DEV
        case "test":
            return AppMode.TEST
        case _:
            msg = f"Unknown application mode: '{mode}'."
            raise ValueError(msg)


def load_app_config(mode: AppMode, /) -> AppConfig:
    """
    Load application configuration.

    Args:
        mode (AppMode): Application mode.

    Returns:
        AppConfig: Application configuration.
    """
    config: EnvConfig = load_env_config(mode)
    return _build_app_config(mode, config)


def load_env_config(mode: AppMode, /) -> EnvConfig:
    """
    Load environment configuration.

    Returns:
        EnvConfig: Environment configuration.
    """
    env_file_path = get_env_file_path(mode)
    config = get_env_config(env_file_path, verbose=True)
    return cast("EnvConfig", config)


def _build_app_config(mode: AppMode, config: EnvConfig, /) -> AppConfig:
    """
    Build application configuration.

    Args:
        mode (AppMode): Application mode.
        config (EnvConfig): Environment configuration.

    Returns:
        AppConfig: Application configuration.
    """
    env_log_level: str = config.get(EnvVariable.LOG_LEVEL, DefaultEnvValue.LOG_LEVEL)
    env_port: str = config.get(EnvVariable.APP_PORT, DefaultEnvValue.APP_PORT)
    env_worker_processes: str = config.get(
        EnvVariable.APP_WORKER_PROCESSES, DefaultEnvValue.APP_WORKER_PROCESSES
    )
    env_recycle_worker_after_requests: str = config.get(
        EnvVariable.APP_RECYCLE_WORKER_AFTER_REQUESTS,
        DefaultEnvValue.APP_RECYCLE_WORKER_AFTER_REQUESTS,
    )
    env_max_concurrent_connections: str = config.get(
        EnvVariable.APP_MAX_CONCURRENT_CONNECTIONS,
        DefaultEnvValue.APP_MAX_CONCURRENT_CONNECTIONS,
    )

    return AppConfig(
        mode=mode,
        path_prefix=config.get(
            EnvVariable.APP_PATH_PREFIX, DefaultEnvValue.APP_PATH_PREFIX
        ),
        version=config.get(EnvVariable.APP_VERSION, DefaultEnvValue.APP_VERSION),
        host=config.get(EnvVariable.APP_HOST, DefaultEnvValue.APP_HOST),
        title=config.get(EnvVariable.APP_TITLE, DefaultEnvValue.APP_TITLE),
        summary=config.get(EnvVariable.APP_SUMMARY, DefaultEnvValue.APP_SUMMARY),
        description=config.get(
            EnvVariable.APP_DESCRIPTION, DefaultEnvValue.APP_DESCRIPTION
        ),
        openapi_url=config.get(
            EnvVariable.OPENAPI_JSON_PATH, DefaultEnvValue.OPENAPI_JSON_PATH
        ),
        swagger_ui_url=config.get(
            EnvVariable.SWAGGER_UI_PATH, DefaultEnvValue.SWAGGER_UI_PATH
        ),
        redoc_url=config.get(EnvVariable.REDOC_PATH, DefaultEnvValue.REDOC_PATH),
        port=_map_to_port(env_port),
        db=_build_db_config(config),
        jwt=_build_jwt_config(config),
        smtp=_build_smtp_config(config),
        contact=_build_app_contact(config),
        license=_build_app_license(config),
        log_level=map_to_log_level(env_log_level),
        message_broker=_build_mb_config(config),
        worker_processes=_get_worker_processes(env_worker_processes),
        max_concurrent_connections=map_to_positive_int(env_max_concurrent_connections),
        recycle_worker_after_requests=map_to_positive_int(
            env_recycle_worker_after_requests
        ),
    )


def _build_smtp_config(config: EnvConfig, /) -> SMTPConfig:
    """
    Build SMTP configuration.

    Args:
        config (EnvConfig): Environment configuration.

    Returns:
        SMTPConfig: SMTP configuration.
    """
    env_port = config.get(EnvVariable.SMTP_PORT, DefaultEnvValue.SMTP_PORT)
    env_template_dir = config.get(
        EnvVariable.EMAIL_TEMPLATES_DIR, DefaultEnvValue.EMAIL_TEMPLATES_DIR
    )

    env_pool_size = config.get(
        EnvVariable.SMTP_CONNECTION_POOL_SIZE, DefaultEnvValue.SMTP_CONNECTION_POOL_SIZE
    )

    return SMTPConfig(
        host=config.get(EnvVariable.SMTP_HOST, DefaultEnvValue.SMTP_HOST),
        email=config.get(EnvVariable.SMTP_EMAIL, DefaultEnvValue.SMTP_EMAIL),
        password=config.get(EnvVariable.SMTP_PASSWORD, DefaultEnvValue.SMTP_PASSWORD),
        email_templates_dir=map_to_absolute_path(env_template_dir),
        connection_pool_size=map_to_positive_int(env_pool_size),
        port=_map_to_port(env_port),
    )


def _build_db_config(config: EnvConfig, /) -> DatabaseConfig:
    """
    Build database configuration.

    Args:
        config (EnvConfig): Environment configuration.

    Returns:
        DBConfig: Database configuration.
    """
    env_url_or_template = config.get(EnvVariable.DB_URL, DefaultEnvValue.DB_URL_TEMPLATE)
    url = build_url_by_template(config, env_url_or_template)

    env_port = config.get(EnvVariable.DB_PORT, DefaultEnvValue.DB_PORT)
    env_pool_recycle_sec = config.get(
        EnvVariable.DB_POOL_RECYCLE_SEC, DefaultEnvValue.DB_POOL_RECYCLE_SEC
    )
    env_pool_timeout_sec = config.get(
        EnvVariable.DB_POOL_TIMEOUT_SEC, DefaultEnvValue.DB_POOL_TIMEOUT_SEC
    )

    pool_size = _get_db_pool_size(config)
    max_pool_overflow = _get_db_max_pool_overflow(pool_size, config)

    return DatabaseConfig(
        schema=config.get(EnvVariable.DB_SCHEMA, DefaultEnvValue.DB_SCHEMA),
        driver=config.get(EnvVariable.DB_DRIVER, DefaultEnvValue.DB_DRIVER),
        host=config.get(EnvVariable.DB_HOST, DefaultEnvValue.DB_HOST),
        db_name=config.get(EnvVariable.DB_NAME, DefaultEnvValue.DB_NAME),
        user=config.get(EnvVariable.DB_USER, DefaultEnvValue.DB_USER),
        password=config.get(EnvVariable.DB_PASSWORD, DefaultEnvValue.DB_PASSWORD),
        pool_recycle_sec=map_to_positive_int(env_pool_recycle_sec),
        pool_timeout_sec=map_to_positive_int(env_pool_timeout_sec),
        port=_map_to_port(env_port),
        pool_size=pool_size,
        max_pool_overflow=max_pool_overflow,
        url=url,
    )


def _build_jwt_config(config: EnvConfig, /) -> TokenConfig:
    """
    Build JWT configuration.

    Args:
        config (EnvConfig): Environment configuration.

    Returns:
        TokenConfig: JWT configuration.
    """
    env_algorithm = config.get(
        EnvVariable.JWT_KEY_SIGNING_ALGORITHM,
        DefaultEnvValue.JWT_KEY_SIGNING_ALGORITHM,
    )
    algorithm = map_to_token_signing_algorithm(env_algorithm)

    private_key_name = config.get(
        EnvVariable.JWT_PRIVATE_KEY_NAME, DefaultEnvValue.JWT_PRIVATE_KEY_NAME
    )
    public_key_name = config.get(
        EnvVariable.JWT_PUBLIC_KEY_NAME, DefaultEnvValue.JWT_PUBLIC_KEY_NAME
    )
    private_key_content, public_key_content = read_or_create_key_pair(
        private_key_name, public_key_name, algorithm
    )

    env_refresh_expires_in = config.get(
        EnvVariable.REFRESH_JWT_EXPIRES_IN,
        DefaultEnvValue.REFRESH_JWT_EXPIRES_IN,
    )
    env_access_expires_in = config.get(
        EnvVariable.ACCESS_JWT_EXPIRES_IN,
        DefaultEnvValue.ACCESS_JWT_EXPIRES_IN,
    )

    env_email_verification_token_expires_in = config.get(
        EnvVariable.EMAIL_VERIFICATION_TOKEN_EXPIRES_IN,
        DefaultEnvValue.EMAIL_VERIFICATION_TOKEN_EXPIRES_IN,
    )

    return TokenConfig(
        algorithm=algorithm,
        public_key_content=public_key_content,
        private_key_content=private_key_content,
        refresh_expires_in=parse_to_timedelta(env_refresh_expires_in),
        access_expires_in=parse_to_timedelta(env_access_expires_in),
        email_verification_token_expires_in=parse_to_timedelta(
            env_email_verification_token_expires_in
        ),
    )


def _build_mb_config(config: EnvConfig, /) -> MessageBrokerConfig:
    """
    Build message broker configuration.

    Args:
        config (EnvConfig): Environment configuration.

    Returns:
        MessageBrokerConfig: Message broker configuration.
    """
    env_url_or_template = config.get(EnvVariable.MB_URL, DefaultEnvValue.MB_URL_TEMPLATE)
    url = build_url_by_template(config, env_url_or_template)

    env_port = config.get(EnvVariable.MB_PORT, DefaultEnvValue.MB_PORT)
    env_connection_timeout_sec = config.get(
        EnvVariable.MB_CONNECTION_TIMEOUT_SEC,
        DefaultEnvValue.MB_CONNECTION_TIMEOUT_SEC,
    )
    env_connection_pool_size = config.get(
        EnvVariable.MB_CONNECTION_POOL_SIZE,
        DefaultEnvValue.MB_CONNECTION_POOL_SIZE,
    )
    env_channel_pool_size = config.get(
        EnvVariable.MB_CHANNEL_POOL_SIZE,
        DefaultEnvValue.MB_CHANNEL_POOL_SIZE,
    )

    return MessageBrokerConfig(
        schema=config.get(EnvVariable.MB_SCHEMA, DefaultEnvValue.MB_SCHEMA),
        host=config.get(EnvVariable.MB_HOST, DefaultEnvValue.MB_HOST),
        user=config.get(EnvVariable.MB_USER, DefaultEnvValue.MB_USER),
        password=config.get(EnvVariable.MB_PASSWORD, DefaultEnvValue.MB_PASSWORD),
        vhost=config.get(EnvVariable.MB_VIRTUAL_HOST, DefaultEnvValue.MB_VIRTUAL_HOST),
        connection_timeout_sec=map_to_positive_int(env_connection_timeout_sec),
        connection_pool_size=map_to_positive_int(env_connection_pool_size),
        channel_pool_size=map_to_positive_int(env_channel_pool_size),
        port=_map_to_port(env_port),
        url=url,
    )


def get_env_file_path(mode: AppMode, /) -> str:
    """
    Get .env file path by application mode.

    Args:
        mode (AppMode): Application mode.

    Raises:
        ValueError: If application mode is unknown.

    Returns:
        str: .env file path.
    """
    match mode:
        case AppMode.PROD:
            return get_cwd_posix_path(EnvFileName.PROD)
        case AppMode.DEV:
            return get_cwd_posix_path(EnvFileName.DEV)
        case AppMode.TEST:
            return get_cwd_posix_path(EnvFileName.TEST)
        case _:
            msg = f"Unknown application mode: '{mode}'."
            raise ValueError(msg)


def _build_app_contact(config: EnvConfig, /) -> AppContact:
    """
    Build application contact information.

    Args:
        config (EnvConfig): Environment configuration.

    Returns:
        AppContact: Application contact information.
    """
    return AppContact(
        name=config.get(EnvVariable.APP_CONTACT_NAME, ""),
        url=config.get(EnvVariable.APP_CONTACT_URL, ""),
        email=config.get(EnvVariable.APP_CONTACT_EMAIL, ""),
    )


def _build_app_license(config: EnvConfig, /) -> AppLicense:
    """
    Build application license information.

    Args:
        config (EnvConfig): Environment configuration.

    Returns:
        AppLicense: Application license information.
    """
    return AppLicense(
        name=config.get(EnvVariable.APP_LICENSE_NAME, ""),
        url=config.get(EnvVariable.APP_LICENSE_URL, ""),
    )


def _get_db_pool_size(config: EnvConfig, /) -> int:
    """
    Get database pool size.

    Args:
        config (EnvConfig): Environment configuration.

    Returns:
        int: Database pool size.
    """
    env_db_pool_size = config.get(EnvVariable.DB_POOL_SIZE, DefaultEnvValue.DB_POOL_SIZE)

    if env_db_pool_size == DefaultEnvValue.DB_POOL_SIZE:
        logical_cpus: int = cpu_count() or WebServer.MIN_DB_CONNECTIONS
        return max(WebServer.MIN_DB_CONNECTIONS, logical_cpus - 1)

    return map_to_positive_int(env_db_pool_size)


def _get_db_max_pool_overflow(db_pool_size: int, config: EnvConfig, /) -> int:
    """
    Get database max pool overflow.

    Args:
        db_pool_size (int): Database pool size.
        config (EnvConfig): Environment configuration.

    Returns:
        int: Database max pool overflow.
    """
    env_db_max_pool_overflow = config.get(
        EnvVariable.DB_MAX_POOL_OVERFLOW, DefaultEnvValue.DB_MAX_POOL_OVERFLOW
    )

    if env_db_max_pool_overflow == DefaultEnvValue.DB_MAX_POOL_OVERFLOW:
        return max(WebServer.MIN_DB_CONNECTIONS, db_pool_size // 2)

    return map_to_positive_int(env_db_max_pool_overflow)


def _get_worker_processes(env_worker_processes: str, /) -> int:
    """
    Get web server worker processes.

    Args:
        env_worker_processes (str): Environment worker processes.

    Returns:
        int: Number of worker processes.
    """
    try:
        worker_processes = int(env_worker_processes)
        _validate_worker_processes(worker_processes)

        if worker_processes > 0:
            return worker_processes
    except ValueError as error:
        msg = (
            f"Invalid number of worker processes: '{env_worker_processes}'. "
            "It must be a non-negative integer."
        )
        raise ValueError(msg) from error
    else:
        return _get_default_worker_processes()


def _validate_worker_processes(worker_processes: int, /) -> None:
    """
    Validate worker processes.

    Args:
        worker_processes (int): Number of worker processes.

    Raises:
        ValueError: Invalid number of worker processes.
    """
    if worker_processes < 0:
        msg = (
            "The number of worker processes must be a "
            f"non-negative integer, got: '{worker_processes}'."
        )
        raise ValueError(msg)


def _get_default_worker_processes() -> int:
    """
    Get default number of worker processes.

    Returns:
        int: Number of worker processes.
    """
    logical_cpus: int = cpu_count() or WebServer.MIN_WORKER_PROCESSES
    return max(WebServer.MIN_WORKER_PROCESSES, logical_cpus)


def _map_to_port(env_port: str) -> int:
    """
    Map environment port to integer server port.

    Args:
        env_port (str): Environment port.

    Returns:
        int: Integer server port.
    """
    try:
        port = int(env_port)
        _validate_port_number(port)
    except ValueError as error:
        msg = f"Port number: '{env_port}' is invalid."
        raise ValueError(msg) from error
    else:
        return port


def _validate_port_number(port: int) -> None:
    """
    Validate port number.

    Args:
        port (int): Port number.

    Raises:
        ValueError: Port number is invalid.
    """
    if not WebServer.MIN_PORT <= port <= WebServer.MAX_PORT:
        msg = (
            "The port must be an integer in the range "
            f"from {WebServer.MIN_PORT} to {WebServer.MAX_PORT}."
        )
        raise ValueError(msg)
