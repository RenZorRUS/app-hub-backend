"""Contains the URL configurations of the Tic Tac Toe application."""

from collections.abc import Callable
from functools import wraps
from re import compile as re_compile
from string import Template

from tic_tac_toe.internals.adapters.consts.url import UrlTemplateFormat
from tic_tac_toe.internals.core.domains.configs.app import EnvConfig

type UrlFormatter = Callable[[str, EnvConfig], str]


def build_url_by_template(config: EnvConfig, template: str, /) -> str:
    """
    Substitute environment variables in the URL template.

    Args:
        config (dict): Environment configuration.
        template (str): URL template string.

    Returns:
        str: URL with substituted environment variables.
    """
    url_format = _get_url_template_format(template)
    return _substitute_env_in_url_template(template, url_format, config)


def _get_url_template_format(template: str, /) -> UrlTemplateFormat:
    """
    Determine the format of the URL template.

    Args:
        template (str): URL in plain text, `string.Template`, `str.format` \
            or in old-style `%` formatting.

    Returns:
        UrlTemplateFormat: URL template format.
    """
    re_dollar = re_compile(r"\$[A-Za-z_]\w*")  # $name
    if re_dollar.match(template):
        return UrlTemplateFormat.TEMPLATE

    re_dollar_braced = re_compile(r"\$\{[A-Za-z_]\w*\}")  # ${name}
    if re_dollar_braced.match(template):
        return UrlTemplateFormat.TEMPLATE

    re_braced = re_compile(r"\{[A-Za-z_]\w*\}")  # {name}
    if re_braced.match(template):
        return UrlTemplateFormat.FORMAT

    re_old_percent = re_compile(r"%[A-Za-z_]\w*")  # %name
    if re_old_percent.match(template):
        return UrlTemplateFormat.OLD

    return UrlTemplateFormat.PLAIN


def _substitute_env_in_url_template(
    template: str, url_format: UrlTemplateFormat, config: EnvConfig, /
) -> str:
    """
    Substitute environment variables in the URL template.

    Args:
        template (str): URL template.
        url_format (StrFormat): URL template format.
        config (EnvConfig): Environment configuration.

    Returns:
        str: URL with substituted environment variables.
    """
    if url_format is UrlTemplateFormat.PLAIN:
        return template

    if url_format is UrlTemplateFormat.TEMPLATE:
        return _build_url_by_str_template(template, config)

    if url_format is UrlTemplateFormat.FORMAT:
        return _build_url_by_str_format(template, config)

    return _build_url_by_str_old_percent(template, config)


def _handle_env_var_missing(func: UrlFormatter, /) -> UrlFormatter:
    """
    Handle missing environment variables in URL template.

    Args:
        func (UrlFormatter): URL formatter function.

    Returns:
        UrlFormatter: Wrapped URL formatter function.
    """

    @wraps(func)
    def wrapper(url_template: str, env_config: EnvConfig, /) -> str:
        try:
            url = func(url_template, env_config)
        except KeyError as error:
            msg = (
                f"Environment variable '{error.args[0]}' is missing, "
                "which is required to build the connection URL. "
                "Please make sure it is present in the environment file."
            )
            raise KeyError(msg) from error
        else:
            return url

    return wrapper


@_handle_env_var_missing
def _build_url_by_str_template(template: str, config: EnvConfig, /) -> str:
    """
    Build connection URL by substituting environment variables using `string.Template`.

    Args:
        template (str): URL template from configuration.
        config (EnvConfig): Environment configuration.

    Returns:
        str: URL with substituted environment variables.
    """
    str_template = Template(template)
    return str_template.substitute(config)


@_handle_env_var_missing
def _build_url_by_str_format(template: str, config: EnvConfig, /) -> str:
    """
    Build connection URL by formatting string.

    Args:
        template (str): URL template from configuration.
        config (EnvConfig): Environment configuration.

    Returns:
        str: URL with substituted environment variables.
    """
    return template.format(**config)


@_handle_env_var_missing
def _build_url_by_str_old_percent(template: str, config: EnvConfig, /) -> str:
    """
    Build connection URL by old-style `%` format.

    Args:
        template (str): URL template from configuration.
        config (EnvConfig): Environment configuration.

    Returns:
        str: URL with substituted environment variables.
    """
    return template % config
