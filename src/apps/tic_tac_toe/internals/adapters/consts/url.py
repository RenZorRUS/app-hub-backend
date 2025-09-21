"""Contains the url constants of the Tic Tac Toe application."""

from enum import StrEnum


class UrlTemplateFormat(StrEnum):
    """URL format."""

    TEMPLATE = "template"
    FORMAT = "format"
    PLAIN = "plain"
    OLD = "old"
