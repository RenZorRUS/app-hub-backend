"""Contains the database query builders implementations of the Tic Tac Toe application."""

from collections.abc import Mapping, Sequence
from functools import partial
from typing import Any, Self, cast

from sqlalchemy import (
    Delete,
    Select,
    Update,
    and_,
    asc,
    delete,
    desc,
    func,
    insert,
    not_,
    or_,
    select,
    update,
)
from sqlalchemy.orm import MappedColumn
from sqlalchemy.sql.dml import ReturningDelete, ReturningInsert, ReturningUpdate
from sqlalchemy.sql.elements import ColumnElement
from tic_tac_toe.internals.adapters.models.base import (
    SqlModelBase,
)
from tic_tac_toe.internals.core.consts.filters import FilterKey
from tic_tac_toe.internals.core.domains.dtos.filters import (
    And,
    Comparable,
    Containable,
    ContainableBy,
    ContainableInItself,
    Equatable,
    FilterExpr,
    FilterOptions,
    Filters,
    FilterStr,
    FilterValue,
    Intermediate,
    LengthMeasurable,
    Not,
    Nullable,
    Or,
    Order,
    SideEquatable,
)

type QueryWithWhere = Select[Any] | Update | Delete


class DBQueryBuilder[T: type[SqlModelBase]]:
    """SQLAlchemy database query builder implementation."""

    @classmethod
    def build_filtered_select(
        cls: type[Self], model: T, options: FilterOptions, /
    ) -> Select[tuple[T, ...]]:
        """
        Build a select query based on FindOptions.

        Args:
            model (T): SQLAlchemy model class.
            options (FindOptions): Find entity options.

        Returns:
            Select[tuple[T, ...]]: SQLAlchemy select query.
        """
        cls._check_find_options(options)

        query = cls._add_where_to_base_query(model, options.where, select(model))

        is_model_has_column = partial(hasattr, model)
        model_orders = [
            order for order in options.order_by if is_model_has_column(order.field)
        ]

        get_model_column: partial[MappedColumn[Any]] = partial(getattr, model)
        for order in model_orders:
            column = get_model_column(order.field)
            query = (
                query.order_by(asc(column))
                if order.direction is Order.ASC
                else query.order_by(desc(column))
            )

        return query.offset(options.offset).limit(options.limit)

    @classmethod
    def build_filtered_update(
        cls: type[Self],
        model: T,
        options: FilterExpr,
        values: Mapping[str, Any],
        /,
    ) -> Update[tuple[T, ...]]:
        """
        Build an update query based on filter options.

        Args:
            model (T): SQLAlchemy model class.
            options (FilterExpr): Filter options.
            values (Mapping[str, Any]): A dictionary of column names and new values.

        Returns:
            Update[tuple[T, ...]]: SQLAlchemy update query.
        """
        query = update(model).values(values)
        return cls._add_where_to_base_query(model, options, query)

    @classmethod
    def build_filtered_returning_update(
        cls: type[Self],
        model: T,
        options: FilterExpr,
        values: Mapping[str, Any],
        /,
    ) -> ReturningUpdate[tuple[T, ...]]:
        """
        Build an update query based on filter options.

        Args:
            model (T): SQLAlchemy model class.
            options (FilterExpr): Filter options.
            values (Mapping[str, Any]): A dictionary of column names and new values.

        Returns:
            Update[tuple[T, ...]]: SQLAlchemy update query.
        """
        query = update(model).values(values).returning(model)
        return cls._add_where_to_base_query(model, options, query)

    @classmethod
    def build_returning_insert(
        cls: type[Self],
        model: T,
        values: Mapping[str, Any] | Sequence[Mapping[str, Any]],
        /,
    ) -> ReturningInsert[tuple[T, ...]]:
        """
        Build an insert query.

        Args:
            model (T): SQLAlchemy model class.
            values (Mapping[str, Any] | Sequence[Mapping[str, Any]]): A dictionary of \
                column names and values for a single row, or a list of such dictionaries \
                for multiple rows.

        Returns:
            ReturningInsert[tuple[T, ...]]: SQLAlchemy insert query.
        """
        return insert(model).values(values).returning(model)

    @classmethod
    def build_filtered_delete(
        cls: type[Self], model: T, options: FilterExpr, /
    ) -> Delete[tuple[T, ...]]:
        """
        Build a delete query based on filter options.

        Args:
            model (T): SQLAlchemy model class.
            options (FilterExpr): Filter expression DTO.

        Returns:
            Delete: SQLAlchemy delete query.
        """
        query = delete(model)
        return cls._add_where_to_base_query(model, options, query)

    @classmethod
    def build_filtered_returning_delete(
        cls: type[Self],
        model: T,
        options: FilterExpr,
        /,
    ) -> ReturningDelete[tuple[T, ...]]:
        """
        Build a delete query based on filter options.

        Args:
            model (T): SQLAlchemy model class.
            options (FilterExpr): Filter expression DTO.

        Returns:
            Delete: SQLAlchemy delete query.
        """
        query = delete(model).returning(model)
        return cls._add_where_to_base_query(model, options, query)

    @classmethod
    def _add_where_to_base_query[Q: QueryWithWhere](
        cls: type[Self], model: T, options: FilterExpr, query: Q, /
    ) -> Q:
        """
        Add WHERE clause to a query based on filter options.

        Args:
            model (T): SQLAlchemy model class.
            options (FilterExpr): Filter expression DTO.
            query (Q): SQLAlchemy query.

        Returns:
            Q: SQLAlchemy query.
        """
        if options:
            where = cls._build_where_clause(model, options)
            query = query if where is None else query.where(where)

        return query

    @classmethod
    def _build_where_clause(
        cls: type[Self], model: type[SqlModelBase], filter_expr: FilterExpr, /
    ) -> ColumnElement[bool] | None:
        """
        Recursively builds the SQLAlchemy WHERE clause from FilterExpr DTOs.

        Args:
            model (type[SqlModelBase): The SQLAlchemy model class.
            filter_expr (FilterExpr): The filter expression DTO (Filter, And, Or, Not).

        Returns:
            ColumnElement[bool] | None: The SQLAlchemy condition or None if empty.
        """
        match filter_expr:
            case And() as and_conds:
                return cls._build_where_clause_from_conditions(model, and_conds)
            case Or() as or_conds:
                return cls._build_where_clause_from_conditions(model, or_conds)
            case Not() as not_cond:
                return cls._build_where_clause_from_not_cond(model, not_cond)
            case dict() as filters:
                return cls._build_where_clause_from_filters(model, filters)
            case _:
                msg = f"Unknown filter expression type: '{type(filter_expr)}'."
                raise ValueError(msg)

    @classmethod
    def _build_where_clause_from_conditions(
        cls: type[Self], model: type[SqlModelBase], conditions: And | Or, /
    ) -> ColumnElement[bool] | None:
        """
        Recursively builds the SQLAlchemy WHERE clause from AND or OR conditions.

        Args:
            model (type[SqlModelBase): The SQLAlchemy model class.
            conditions (And | Or): The AND or OR conditions.

        Returns:
            ColumnElement[bool] | None: The SQLAlchemy condition or None if empty.
        """
        build_where = partial(cls._build_where_clause, model)
        raw_wheres = map(build_where, conditions.clauses)

        if not (wheres := [c for c in raw_wheres if c is not None]):
            return None
        if len(wheres) == 1:
            return wheres[0]

        return and_(*wheres) if isinstance(conditions, And) else or_(*wheres)

    @classmethod
    def _build_where_clause_from_not_cond(
        cls: type[Self], model: type[SqlModelBase], cond: Not, /
    ) -> ColumnElement[bool] | None:
        """
        Recursively builds the SQLAlchemy WHERE clause from NOT condition.

        Args:
            model (type[SqlModelBase): The SQLAlchemy model class.
            cond (Not): The NOT condition.

        Returns:
            ColumnElement[bool] | None: The SQLAlchemy condition or None if empty.
        """
        where = cls._build_where_clause(model, cond.clause)
        # Not(None) is ambiguous, treat as no condition
        return not_(where) if where is not None else None

    @classmethod
    def _build_where_clause_from_filters(
        cls: type[Self], model: type[SqlModelBase], filters: Filters, /
    ) -> ColumnElement[bool] | None:
        """
        Build the SQLAlchemy WHERE clause from a Filter mapping.

        Args:
            model (type[SqlModelBase): The SQLAlchemy model class.
            filters (Filter): The filter mapping.

        Returns:
            ColumnElement[bool] | None: The SQLAlchemy condition or None if empty.
        """
        model_filters: Sequence[tuple[str, FilterValue]] = tuple(
            (field, options)
            for field, options in filters.items()
            if hasattr(model, field)
        )

        get_model_column = partial(getattr, model)
        raw_conditions: Sequence[ColumnElement[bool] | None] = [
            cls._apply_field_filters(get_model_column(field), options)
            for field, options in model_filters
        ]

        if not (conditions := [c for c in raw_conditions if c is not None]):
            return None

        return conditions[0] if len(conditions) == 1 else and_(*conditions)

    @classmethod
    def _apply_field_filters(
        cls: type[Self],
        column: MappedColumn[Any],
        value: FilterValue,
    ) -> ColumnElement[bool] | None:
        """
        Apply filters from a DTO to a specific SQLAlchemy column.

        Args:
            column: The SQLAlchemy column object.
            value: The filter value for the model field.

        Returns:
            ColumnElement[bool] | None: The SQLAlchemy condition or None.
        """
        raw_conditions: Sequence[ColumnElement[bool] | None] = (
            cls._build_is_null_clause(column, value),
            cls._build_between_clause(column, value),
            cls._build_contains_clause(column, value),
            cls._build_containable_by_clause(column, value),
            *cls._build_equatable_clause(column, value),
            *cls._build_side_equatable_clause(column, value),
            *cls._build_comparable_clauses(column, value),
            *cls._build_containable_clauses(column, value),
            *cls._build_str_operations_clauses(column, value),
            *cls._build_length_measurable_clauses(column, value),
        )

        if not (conditions := [c for c in raw_conditions if c is not None]):
            return None

        return conditions[0] if len(conditions) == 1 else and_(*conditions)

    @staticmethod
    def _check_find_options(options: FilterOptions, /) -> None:
        """
        Check filter options for invalid values.

        Args:
            options (FilterOptions): Filter options.
        """
        if options.limit < 0:
            msg = f"Limit: '{options.limit}' is invalid. Limit cannot be negative. "
            raise ValueError(msg)

        if options.offset < 0:
            msg = f"Offset: '{options.offset}' is invalid. Offset cannot be negative. "
            raise ValueError(msg)

    @staticmethod
    def _build_is_null_clause(
        column: MappedColumn[Any], value: FilterValue, /
    ) -> ColumnElement[bool] | None:
        """
        Build a SQLAlchemy expression for checking if a column is null.

        Args:
            column (MappedColumn[Any]): The column to check.
            value (FilterValue): The filter value.

        Returns:
            ColumnElement[bool] | None: The SQLAlchemy expression for checking \
                if the column is null.
        """
        filters = cast("Nullable", value)

        if (is_null := filters.get(FilterKey.IS_NULL, None)) is None:
            return None

        return column.is_(None) if is_null else column.is_not(None)

    @staticmethod
    def _build_equatable_clause(
        column: MappedColumn[Any], value: FilterValue, /
    ) -> list[ColumnElement[bool]]:
        """
        Build a SQLAlchemy expression for checking if a column is equal to a value.

        Args:
            column (MappedColumn[Any]): The column to check.
            value (FilterValue): The filter value.

        Returns:
            list[ColumnElement[bool]]: A list of SQLAlchemy expressions for \
                checking if the column is equal to the value.
        """
        elements: Sequence[ColumnElement[bool]] = []
        filters = cast("Equatable[Any]", value)

        if (equal := filters.get(FilterKey.EQUAL, None)) is not None:
            elements.append(column == equal)
        if (not_equal := filters.get(FilterKey.NOT_EQUAL, None)) is not None:
            elements.append(column != not_equal)

        return elements

    @staticmethod
    def _build_side_equatable_clause(
        column: MappedColumn[Any], value: FilterValue, /
    ) -> list[ColumnElement[bool]]:
        """
        Build a SQLAlchemy expression.

        For checking if a column starts or ends with a value.

        Args:
            column (MappedColumn[Any]): The column to check.
            value (FilterValue): The filter value.

        Returns:
            list[ColumnElement[bool]]: A list of SQLAlchemy expressions for \
                checking if the column starts or ends with the value.
        """
        elements: Sequence[ColumnElement[bool]] = []
        filters = cast("SideEquatable[Any]", value)

        if (startswith := filters.get(FilterKey.STARTSWITH, None)) is not None:
            elements.append(column.startswith(startswith))
        if (endswith := filters.get(FilterKey.ENDSWITH, None)) is not None:
            elements.append(column.endswith(endswith))

        return elements

    @staticmethod
    def _build_comparable_clauses(
        column: MappedColumn[Any], value: FilterValue, /
    ) -> list[ColumnElement[bool]]:
        """
        Build a SQLAlchemy expression for checking if a column is compared to a value.

        Args:
            column (MappedColumn[Any]): The column to check.
            value (FilterValue): The filter value.

        Returns:
            list[ColumnElement[bool]]: A list of SQLAlchemy expressions for \
                checking if the column is compared to the value.
        """
        elements: Sequence[ColumnElement[bool]] = []
        filters = cast("Comparable[Any]", value)

        if (gt := filters.get(FilterKey.GT, None)) is not None:
            elements.append(column > gt)
        if (gte := filters.get(FilterKey.GTE, None)) is not None:
            elements.append(column >= gte)
        if (lt := filters.get(FilterKey.LT, None)) is not None:
            elements.append(column < lt)
        if (lte := filters.get(FilterKey.LTE, None)) is not None:
            elements.append(column <= lte)

        return elements

    @staticmethod
    def _build_between_clause(
        column: MappedColumn[Any], value: FilterValue, /
    ) -> ColumnElement[bool] | None:
        """
        Build a SQLAlchemy expression for checking if a column is between two values.

        Args:
            column (MappedColumn[Any]): The column to check.
            value (FilterValue): The filter value.

        Returns:
            ColumnElement[bool] | None: The SQLAlchemy expression for checking \
                if the column is between the two values.
        """
        filters = cast("Intermediate[Any]", value)

        if (between := filters.get(FilterKey.BETWEEN, None)) is None:
            return None

        try:
            low, high = between
            return column.between(low, high)
        except (TypeError, ValueError) as error:
            msg = (
                "Invalid query filter between clause. The value must be a tuple with "
                "two elements representing the lower and upper bounds, respectively."
            )
            raise ValueError(msg) from error

    @staticmethod
    def _build_containable_clauses(
        column: MappedColumn[Any], value: FilterValue, /
    ) -> list[ColumnElement[bool]]:
        """
        Build a SQLAlchemy expression for checking if a column is contained in a value.

        Args:
            column (MappedColumn[Any]): The column to check.
            value (FilterValue): The filter value.

        Returns:
            list[ColumnElement[bool]]: A list of SQLAlchemy expressions for \
                checking if the column is contained in the value.
        """
        elements: Sequence[ColumnElement[bool]] = []
        filters = cast("Containable[Any]", value)

        if (in_ := filters.get(FilterKey.IN, None)) is not None:
            elements.append(column.in_(in_))
        if (not_in := filters.get(FilterKey.NOT_IN, None)) is not None:
            elements.append(column.notin_(not_in))

        return elements

    @staticmethod
    def _build_contains_clause(
        column: MappedColumn[Any], value: FilterValue, /
    ) -> ColumnElement[bool] | None:
        """
        Build a SQLAlchemy expression for checking if a column contains a value.

        Args:
            column (MappedColumn[Any]): The column to check.
            value (FilterValue): The filter value.

        Returns:
            ColumnElement[bool] | None: The SQLAlchemy expression for checking \
                if the column contains the value.
        """
        filters = cast("ContainableInItself[Any]", value)

        if (contains := filters.get(FilterKey.CONTAINS, None)) is not None:
            return column.contains(contains)

        return None

    @staticmethod
    def _build_containable_by_clause(
        column: MappedColumn[Any], value: FilterValue, /
    ) -> ColumnElement[bool] | None:
        """
        Build a SQLAlchemy expression for checking if a column is contained by a value.

        Args:
            column (MappedColumn[Any]): The column to check.
            value (FilterValue): The filter value.

        Returns:
            ColumnElement[bool] | None: The SQLAlchemy expression for checking \
                if the column is contained by the value.
        """
        filters = cast("ContainableBy[Any]", value)

        if (contained_by := filters.get(FilterKey.CONTAINED_BY, None)) is not None:
            # For PostgreSQL (ex: ARRAY[2] <@ ARRAY[1,2,3] equals True)
            return column.op("<@")(contained_by)

        return None

    @staticmethod
    def _build_str_operations_clauses(
        column: MappedColumn[Any], value: FilterValue, /
    ) -> list[ColumnElement[bool]]:
        """
        Build a SQLAlchemy expression for checking if a column matches a pattern.

        Args:
            column (MappedColumn[Any]): The column to check.
            value (FilterValue): The filter value.

        Returns:
            list[ColumnElement[bool]]: A list of SQLAlchemy expressions for \
                checking if the column matches the pattern.
        """
        elements: Sequence[ColumnElement[bool]] = []
        filters = cast("FilterStr", value)

        if (like := filters.get(FilterKey.LIKE, None)) is not None:
            elements.append(column.like(like))
        if (ilike := filters.get(FilterKey.ILIKE, None)) is not None:
            elements.append(column.ilike(ilike))

        return elements

    @staticmethod
    def _build_length_measurable_clauses(
        column: MappedColumn[Any], value: FilterValue, /
    ) -> list[ColumnElement[bool]]:
        """
        Build a list of SQLAlchemy expressions for filtering queries by length.

        Args:
            column (MappedColumn[Any]): The column to check.
            value (FilterValue): The filter value.

        Returns:
            list[ColumnElement[bool]]: A list of SQLAlchemy expressions \
                for filtering queries by length.
        """
        elements: Sequence[ColumnElement[bool]] = []
        filters = cast("LengthMeasurable", value)

        if (length := filters.get(FilterKey.LENGTH, None)) is not None:
            elements.append(func.length(column) == length)
        if (length_gt := filters.get(FilterKey.LENGTH_GT, None)) is not None:
            elements.append(func.length(column) > length_gt)
        if (length_gte := filters.get(FilterKey.LENGTH_GTE, None)) is not None:
            elements.append(func.length(column) >= length_gte)
        if (length_lt := filters.get(FilterKey.LENGTH_LT, None)) is not None:
            elements.append(func.length(column) < length_lt)
        if (length_lte := filters.get(FilterKey.LENGTH_LTE, None)) is not None:
            elements.append(func.length(column) <= length_lte)

        return elements
