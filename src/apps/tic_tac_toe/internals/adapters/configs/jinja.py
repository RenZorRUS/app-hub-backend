"""Contains the jinja configuration of the Tic Tac Toe application."""

from jinja2 import (
    Environment as JinjaEnvironment,
)
from jinja2 import (
    FileSystemBytecodeCache,
    FileSystemLoader,
)
from tic_tac_toe.internals.adapters.consts.data import Encoding
from tic_tac_toe.internals.core.consts.app import AppMode


def build_jinja_env(email_templates_dir: str, mode: AppMode, /) -> JinjaEnvironment:
    """
    Build Jinja environment.

    Args:
        email_templates_dir (str): Email template directory.
        mode (AppMode): Application mode.

    Returns:
        JinjaEnvironment: Jinja environment.
    """
    is_not_prod = mode is not AppMode.PROD

    jinja_bytecode_cache_dir = f"{email_templates_dir}/.jinja"
    jinja_bytecode_cache = FileSystemBytecodeCache(jinja_bytecode_cache_dir)
    jinja_file_loader = FileSystemLoader(
        email_templates_dir, followlinks=True, encoding=Encoding.UTF_8
    )

    return JinjaEnvironment(
        bytecode_cache=jinja_bytecode_cache,
        loader=jinja_file_loader,
        auto_reload=is_not_prod,
        lstrip_blocks=True,
        enable_async=True,
        trim_blocks=True,
        autoescape=True,
    )
