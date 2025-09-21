"""Contains the loop configurations of the Tic Tac Toe application."""

from asyncio import get_running_loop, set_event_loop_policy

from uvloop import EventLoopPolicy, Loop, new_event_loop


def get_or_create_uv_loop() -> Loop:
    """Return the current running uvloop, or create a new one."""
    try:
        loop = get_running_loop()
        return loop if isinstance(loop, Loop) else new_event_loop()
    except RuntimeError:
        # If the current event loop is not running, create a new one.
        return new_event_loop()


def install_uvloop() -> None:
    """Install uvloop as current process-wide event loop policy."""
    uvloop_policy = EventLoopPolicy()
    set_event_loop_policy(uvloop_policy)
