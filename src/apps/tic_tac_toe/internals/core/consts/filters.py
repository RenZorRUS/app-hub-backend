"""Contains constants related to filtering and ordering."""

from enum import IntEnum, StrEnum


class DefaultFilter(IntEnum):
    """Used to specify the default filter values."""

    LIMIT = 25
    OFFSET = 0


class Order(StrEnum):
    """Used to specify the order of the result."""

    ASC = "asc"
    DESC = "desc"


class FilterKey(StrEnum):
    """Used to specify the filter keys."""

    # Nullable keys
    IS_NULL = "is_null"

    # Equatable keys
    EQUAL = "equal"
    NOT_EQUAL = "not_equal"

    # Side equatable keys
    STARTSWITH = "startswith"
    ENDSWITH = "endswith"

    # Comparable keys
    GT = "gt"
    GTE = "gte"
    LT = "lt"
    LTE = "lte"

    # Intermediate keys
    BETWEEN = "between"

    # Containable keys
    IN = "in_"
    NOT_IN = "not_in"

    # Containable in itself keys
    CONTAINS = "contains"

    # Containable by keys
    CONTAINED_BY = "contained_by"

    # Length measurable keys
    LENGTH = "length"
    LENGTH_GT = "length_gt"
    LENGTH_GTE = "length_gte"
    LENGTH_LT = "length_lt"
    LENGTH_LTE = "length_lte"

    # Find strings keys
    LIKE = "like"
    ILIKE = "ilike"
