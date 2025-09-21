"""Contains the pool implementations of the Tic Tac Toe application."""

from abc import ABC, abstractmethod
from asyncio import Lock as AsyncLock
from asyncio import Queue as AsyncQueue
from asyncio import ensure_future
from asyncio import gather as asyncio_gather
from collections.abc import Awaitable, Callable
from contextlib import AbstractAsyncContextManager
from types import TracebackType
from typing import (
    Any,
    Final,
    Self,
)

from tic_tac_toe.internals.utils.async_tools import create_task

type ConstructorType = Callable[..., Awaitable[PoolInstanceBase]]


class PoolInstanceBase(ABC):
    """Base class for all the pool instance classes."""

    @abstractmethod
    async def close(self: Self, /) -> None:
        """Close the pool instance."""
        raise NotImplementedError


class AsyncPool[T: Any]:
    """
    An asynchronous pool implementation.

    This pool implementation is designed to work with asynchronous constructors.
    It can be used to limit the number of concurrently created objects.

    The pool is thread-safe and can be used with multiple event loops.
    """

    __slots__: Final = (
        "_closed",
        "_constructor",
        "_constructor_args",
        "_created",
        "_item_set",
        "_items",
        "_lock",
        "_max_size",
        "loop",
    )

    def __init__(
        self: Self,
        constructor: ConstructorType,
        *args: Any,  # noqa: ANN401 # constructor can have any arguments
        max_size: int | None = None,
    ) -> None:
        """
        Initialize the pool instance.

        Args:
            constructor (ConstructorType): Asynchronous constructor function.
            *args (Any): Additional arguments to pass to the constructor.
            max_size (int | None): Maximum number of items in the pool.
            loop (AbstractEventLoop | None): Event loop used by connection.
        """
        self._closed = False
        self._constructor: Callable[..., Awaitable[Any]] = constructor
        self._constructor_args: tuple[Any, ...] = args or ()
        self._created: int = 0
        self._item_set: set[PoolInstanceBase] = set()
        self._items: AsyncQueue[T] = AsyncQueue()
        self._lock: AsyncLock = AsyncLock()
        self._max_size: int | None = max_size

    def is_pool_closed(self: Self, /) -> bool:
        """Check if the pool is closed."""
        return self._closed

    def acquire(self: Self, /) -> "PoolItemAsyncContextManager[T]":
        """
        Acquire an item from the pool.

        Returns:
            PoolItemContextManager[T]: Context manager for the acquired item.
        """
        if self._closed:
            msg = "Failed to acquire item from closed pool."
            raise RuntimeError(msg)

        return PoolItemAsyncContextManager[T](self)

    def _has_released_items(self: Self, /) -> bool:
        return self._items.qsize() > 0

    def _is_pool_overflow(self: Self, /) -> bool:
        if self._max_size:
            is_pool_at_max_capacity = self._created >= self._max_size
            return is_pool_at_max_capacity or self._has_released_items()

        return self._has_released_items()

    async def _create_item(self: Self, /) -> T:
        if self._closed:
            msg = "Cannot create a new item instance because the pool is closed."
            raise RuntimeError(msg)

        async with self._lock:
            if self._is_pool_overflow():
                return await self._items.get()

            item = await self._constructor(*self._constructor_args)
            self._created += 1
            self._item_set.add(item)

            return item

    async def _get(self: Self, /) -> T:
        if self._closed:
            msg = "Failed to get item from closed pool."
            raise RuntimeError(msg)

        if self._is_pool_overflow():
            return await self._items.get()

        return await self._create_item()

    def put(self: Self, item: T, /) -> None:
        """Put an item back into the pool."""
        if self._closed:
            msg = "Failed to put item into closed pool."
            raise RuntimeError(msg)

        self._items.put_nowait(item)

    async def close(self: Self, /) -> None:
        """Close the pool."""
        async with self._lock:
            self._closed = True

            if tasks := [create_task(item.close) for item in self._item_set]:
                await asyncio_gather(*tasks, return_exceptions=True)

    async def __aenter__(self: Self, /) -> "AsyncPool[T]":
        """Enter the context manager."""
        return self

    async def __aexit__(
        self: Self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
        /,
    ) -> None:
        """
        Exit the context manager.

        Args:
            exc_type (type[BaseException] | None): Exception type.
            exc_val (BaseException | None): Exception value.
            exc_tb (TracebackType | None): Exception traceback.
        """
        if self._closed:
            return

        coroutine = self.close()
        await ensure_future(coroutine)


class PoolItemAsyncContextManager[T: Any](AbstractAsyncContextManager[T]):
    """Pool item context manager."""

    __slots__: Final = ("item", "pool")

    def __init__(self: Self, pool: AsyncPool[T], /) -> None:
        """
        Initialize the pool item context manager.

        Args:
            pool (AsyncPool[T]): Pool instance.
        """
        self.pool = pool
        self.item: T

    async def __aenter__(self: Self, /) -> T:
        """Enter the asyncronous context manager."""
        self.item = await self.pool._get()  # pyright: ignore[reportPrivateUsage] # noqa: SLF001
        return self.item

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Exit the asyncronous context manager."""
        if self.item is not None:
            self.pool.put(self.item)
