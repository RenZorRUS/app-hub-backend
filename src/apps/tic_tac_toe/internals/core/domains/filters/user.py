"""Contains the core user queries filter options of Tic Tac Toe application."""

from typing import TypedDict

from tic_tac_toe.internals.core.domains.dtos.filters import (
    FilterBool,
    FilterDateTime,
    FilterNumber,
    FilterStr,
)


class FilterUser(TypedDict, total=False):
    """Filter users options."""

    id: FilterNumber[int]
    email: FilterStr
    name: FilterStr
    password_hash: FilterStr
    is_active: FilterBool
    created_at: FilterDateTime
    updated_at: FilterDateTime
    deleted_at: FilterDateTime
    last_login_at: FilterDateTime
    email_verified_at: FilterDateTime
    email_verification_token: FilterStr
    email_verification_sent_at: FilterDateTime
    password_reset_token: FilterStr
    password_reset_sent_at: FilterDateTime
