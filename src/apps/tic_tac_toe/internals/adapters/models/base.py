"""Contains the base database models of the Tic Tac Toe application."""

from datetime import datetime
from typing import Annotated, ClassVar

from sqlalchemy import BigInteger, DateTime, MetaData, SmallInteger, String
from sqlalchemy.orm import DeclarativeBase, mapped_column

type SmallInt = int
type BigInt = int
type Str255 = str

# Represents as BIGSERIAL in Postgres, NOT NULL
type ID = Annotated[int, mapped_column(primary_key=True, autoincrement=True)]
type DeletedAt = Annotated[datetime | None, mapped_column("deleted_at")]
type CreatedAt = Annotated[
    datetime,
    mapped_column("created_at", nullable=False, default=datetime.now),
]
type UpdatedAt = Annotated[
    datetime,
    mapped_column(
        "updated_at",
        nullable=False,
        default=datetime.now,
        onupdate=datetime.now,
    ),
]

sqlalchemy_tables_metadata = MetaData(schema="tic_tac_toe")


class SqlModelBase(DeclarativeBase):
    """
    Sql base database model.

    1. SQLAlchemy represents DB table as Python class `Table`.
    2. To create a model that maps to a DB table, we should use ORM Mapped Classes.

        - ORM Mapped Classes indirectly creates `Table`.

    3. To describe the structure of our DB in terms of Python objects SQLAlchemy \
        needs a central registry of all `Table`s.
    4. `MetaData` class serves as a central registry and container for all `Table`s.
    5. It provides a Pythonic representation of our DB's schema, allowing SQLAlchemy \
        to manage, interact with, and build queries against our DB.
    6. `DeclarativeBase` is creates `MetaData` for us automatically
    7. `DeclarativeBase` is creates `registry` for us automatically

        - `registry` is the central “mapper configuration”, a set of ORM mapped classes \
            will coordinate with each other via this registry
    """

    metadata = sqlalchemy_tables_metadata
    type_annotation_map: ClassVar = {
        SmallInt: SmallInteger,
        BigInt: BigInteger,
        Str255: String(255),
        ID: BigInteger,
        CreatedAt: DateTime,
        UpdatedAt: DateTime,
        DeletedAt: DateTime,
    }
