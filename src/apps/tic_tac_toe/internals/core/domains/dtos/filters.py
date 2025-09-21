"""Contains filter data transfer objects (DTOs) of the Tic Tac Toe application."""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from typing import Any, TypedDict

from tic_tac_toe.internals.core.consts.filters import DefaultFilter, Order

type Number = int | float
type FilterValue = (
    FilterNumber[Number]
    | FilterStr
    | FilterBool
    | FilterBytesOptions
    | FilterDateTime
    | FilterDate
    | FilterTime
    | FilterTimedelta
    | FilterList[Any]
    | FilterSet[Any]
    | FilterDict
)
type Filters = Mapping[str, FilterValue]
type FilterExpr = Filters | And | Or | Not


# ------------------------------------------------------------------
# Base Generics
# ------------------------------------------------------------------
class Nullable(TypedDict, total=False):
    """Represents a value that can be nullable."""

    is_null: bool


class Equatable[T: Any](TypedDict, total=False):
    """Represents a value that can be equatable."""

    equal: T
    not_equal: T


class SideEquatable[T: Any](TypedDict, total=False):
    """Represents a value that can be equatable by its left and right sides."""

    startswith: T
    endswith: T


class Comparable[T: Any](TypedDict, total=False):
    """Represents a value that can be compared."""

    gt: T
    gte: T
    lt: T
    lte: T


class Intermediate[T: Any](TypedDict, total=False):
    """Represents a value that can be used as an intermediate value."""

    between: tuple[T, T]


class Containable[T: Any](TypedDict, total=False):
    """Represents a value that can be contained."""

    in_: Iterable[T]
    not_in: Iterable[T]


class ContainableInItself[T: Any](TypedDict, total=False):
    """Represents a value that can be contained in itself."""

    contains: T


class ContainableBy[T: Any](TypedDict, total=False):
    """Represents a value that can be contained by another value."""

    contained_by: Iterable[T]


class LengthMeasurable(TypedDict, total=False):
    """Represents a value that can be measured by its length."""

    length: int
    length_gt: int
    length_gte: int
    length_lt: int
    length_lte: int


# ------------------------------------------------------------------
# Scalars
# ------------------------------------------------------------------
class FilterNumber[T: Number](Equatable[T], Comparable[T], Containable[T], Nullable):
    """Number filter options."""


class FilterStr(
    Equatable[str],
    Containable[str],
    ContainableInItself[str],
    SideEquatable[str],
    Nullable,
    total=False,
):
    """String filter options."""

    like: str
    ilike: str


class FilterBool(Equatable[bool], Nullable):
    """Boolean filter options."""


# ------------------------------------------------------------------
# Bytes / bytearray / memoryview
# ------------------------------------------------------------------
class FilterBytesOptions(
    Equatable[bytes], ContainableInItself[bytes], SideEquatable[bytes], Nullable
):
    """Bytes filter options."""


# ------------------------------------------------------------------
# Datetime family
# ------------------------------------------------------------------
class FilterDateTime(
    Equatable[datetime], Comparable[datetime], Intermediate[datetime], Nullable
):
    """Datetime filter options."""


class FilterDate(Equatable[date], Comparable[date], Intermediate[date], Nullable):
    """Date filter options."""


class FilterTime(Equatable[time], Comparable[time], Intermediate[time], Nullable):
    """Time filter options."""


class FilterTimedelta(Equatable[timedelta], Comparable[timedelta], Nullable):
    """Timedelta filter options."""


# ------------------------------------------------------------------
# Containers / sequences
# ------------------------------------------------------------------
class FilterList[T: Any](
    ContainableInItself[T], ContainableBy[T], LengthMeasurable, Nullable
):
    """List filter options."""


class FilterSet[T: Any](ContainableInItself[T], ContainableBy[T], Nullable):
    """Set filter options."""


class FilterDict(LengthMeasurable, Nullable, total=False):
    """Dict filter options."""


# ------------------------------------------------------------------
#  Boolean AST
# ------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class And:
    """Logical AND filter."""

    clauses: Sequence[FilterExpr] = ()


@dataclass(frozen=True, slots=True)
class Or:
    """Logical OR filter."""

    clauses: Sequence[FilterExpr] = ()


@dataclass(frozen=True, slots=True)
class Not:
    """Logical NOT filter."""

    clause: FilterExpr


# ------------------------------------------------------------------
# Final FindOptions
# ------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class OrderBy:
    """
    Used to specify the order of the result.

    Attributes:
        field: The model field to order by.
        direction: The direction to order by.
    """

    field: str
    direction: Order = Order.ASC


@dataclass(frozen=True, slots=True)
class FilterOptions:
    """
    Used to specify the filter options for a query.

    Attributes:
        limit: The maximum number of entities to return.
        offset: The number of entities to skip.
        where: The filter expression.
        order_by: The order in which to return the entities.
    """

    limit: int = DefaultFilter.LIMIT
    offset: int = DefaultFilter.OFFSET
    where: FilterExpr = field(default_factory=dict[str, FilterValue])
    order_by: Sequence[OrderBy] = field(default_factory=list[OrderBy])
