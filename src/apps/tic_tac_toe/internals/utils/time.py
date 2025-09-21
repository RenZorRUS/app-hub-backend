"""Contains the time utilities of Tic Tac Toe application."""

from datetime import timedelta
from functools import cache
from re import Pattern
from re import compile as re_compile
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Mapping


def parse_to_timedelta(duration: str, /) -> timedelta:
    """
    Parse a duration string to a timedelta object.

    Args:
        duration (str): Duration string.

    Returns:
        timedelta: Parsed timedelta.
    """
    pattern = _get_timedelta_pattern()
    matches = pattern.match(duration)

    if not matches:
        msg = (
            f"Duration: '{duration}' does not match any of the accepted patterns."
            "Please check that duration matches one of the accepted patterns: "
            "'<num>d', '<num>d<num>h', '<num>d<num>h<num>m', '<num>d<num>h<num>m<num>s'. "
            "Examples: '1d', '1d1h', '1d1h1m', '1d1h1m1s'"
        )
        raise ValueError(msg)

    duration_parts: Mapping[str, str] = matches.groupdict()
    timedelta_params: Mapping[str, float] = {
        name: float(value) for name, value in duration_parts.items() if value
    }

    return timedelta(**timedelta_params)


@cache
def _get_timedelta_pattern() -> Pattern[str]:
    """Get a regex pattern to parse time strings to timedelta."""
    timedelta_pattern: Final = (
        r"^((?P<days>[\.\d]+?)d)?"
        r"((?P<hours>[\.\d]+?)h)?"
        r"((?P<minutes>[\.\d]+?)m)?"
        r"((?P<seconds>[\.\d]+?)s)?$"
    )
    return re_compile(timedelta_pattern)
