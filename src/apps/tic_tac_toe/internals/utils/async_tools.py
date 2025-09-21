"""Contains the asynchronous utilities of the Tic Tac Toe application."""

from asyncio import AbstractEventLoop, CancelledError, Future
from collections.abc import Awaitable, Callable, Coroutine
from inspect import iscoroutinefunction as is_coroutine_function
from typing import Any

from tic_tac_toe.internals.adapters.configs.loop import get_or_create_uv_loop

type AsyncResult[T: Any] = Coroutine[Any, Any, T] | Awaitable[T]


def run_func_in_future[T: Any](
    future: Future[AsyncResult[T]],
    func: Callable[..., AsyncResult[T]],
    /,
    *args: Any,  # noqa: ANN401 # func can have any positional arguments
    **kwargs: Any,  # noqa: ANN401 # func can have any keyword arguments
) -> Future[AsyncResult[T]] | None:
    """
    Run the function in the future.

    Args:
        future (Future[AsyncResult[T]]): The future to run the function in.
        func (Callable[..., AsyncResult[T]]): The function to run.
        *args (Any): Positional arguments to pass to the function.
        **kwargs (Any): Keyword arguments to pass to the function.

    Returns:
        Future[AsyncResult[T]] | None: The future or None if the future is already done.
    """
    if future.done():
        return None

    try:
        future.set_result(func(*args, **kwargs))
    except Exception as exc:  # noqa: BLE001
        future.set_exception(exc)

    return future


def create_task[T: Any](
    func: Callable[..., AsyncResult[T]],
    *args: Any,  # noqa: ANN401
    loop: AbstractEventLoop | None = None,
    **kwargs: Any,  # noqa: ANN401
) -> Awaitable[T]:
    """
    Create a task from a coroutine function.

    Args:
        func (Callable[..., AsyncResult[T]]): The coroutine function to create \
              a task from.
        *args (Any): Positional arguments to pass to the function.
        loop (AbstractEventLoop | None): The event loop to use for creating the task.
        **kwargs (Any): Keyword arguments to pass to the function.

    Returns:
        Awaitable[T]: The created task.
    """
    loop = loop or get_or_create_uv_loop()

    if is_coroutine_function(func):
        task = loop.create_task(func(*args, **kwargs))
        task.add_done_callback(_task_done)
        return task

    future = loop.create_future()
    future.add_done_callback(_task_done)
    loop.call_soon(run_func_in_future, future, func, *args, **kwargs)

    return future


def _task_done[T: Any](future: Future[T], /) -> None:
    try:
        if (exc := future.exception()) is not None:
            raise exc
    except CancelledError:
        pass
