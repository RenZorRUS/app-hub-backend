"""Contains the file utilities of the Tic Tac Toe application."""

from collections.abc import Sequence
from pathlib import Path

from tic_tac_toe.internals.adapters.consts.data import Encoding
from tic_tac_toe.internals.adapters.consts.server import App


def map_to_absolute_path(file_path: str, /) -> str:
    """
    Map a relative path to an absolute path.

    Args:
        file_path (str): The relative path to map.

    Returns:
        str: The absolute path.
    """
    path = Path(file_path)

    if path.is_absolute():
        resolved_path = path.resolve()
        return resolved_path.as_posix()

    return get_cwd_posix_path(file_path)


def is_file_exists(file_path: str, /) -> bool:
    """
    Check if file exists.

    Args:
        file_path (str): File path.

    Returns:
        bool: True if file exists, False otherwise.
    """
    path = Path(file_path)
    return path.is_file()


def read_file_content(file_path: str, encoding: str = Encoding.UTF_8, /) -> str:
    """
    Read file content.

    Args:
        file_path (str): File path.
        encoding (str): File encoding.

    Returns:
        str: File content.
    """
    path = Path(file_path)
    return path.read_text(encoding)


def write_to_file(data: str, file_path: str, encoding: str = Encoding.UTF_8, /) -> None:
    """
    Write data to a file (create it if it doesn't exist).

    Args:
        data (str): Data to write.
        file_path (str): File path.
        encoding (str): File encoding.
    """
    path = Path(file_path)
    path.write_text(data, encoding)


def get_cwd_posix_path(file_or_dir_path: str, /) -> str:
    """
    Retrieve the path to a file or directory located in the app's working directory.

    Args:
        file_or_dir_path (str): The file or directory path located \
            in the app's working directory.

    Returns:
        str: The file or directory path in Posix format.
    """
    current_file_path = Path(__file__)

    app_path_parts = _trim_path_parts_to_app_dir(current_file_path.parts, App.DIR)
    app_dir_path = Path(*app_path_parts)
    result_path = app_dir_path.joinpath(file_or_dir_path)

    return result_path.as_posix()


def _trim_path_parts_to_app_dir(
    file_path_parts: Sequence[str], app_dir: str
) -> tuple[str, ...]:
    """
    Trim path parts to app directory.

    Args:
        file_path_parts (Sequence[str]): Path parts (ex: ['path', 'to', 'file']).
        app_dir (str): Application directory.

    Raises:
        FileNotFoundError: If app directory is missing.

    Returns:
        tuple[str, ...]: Trimmed path parts.
    """
    try:
        file_path_parts_end_to_start = file_path_parts[::-1]
        app_dir_index = file_path_parts_end_to_start.index(app_dir)
        app_path_parts_end_to_start = file_path_parts_end_to_start[app_dir_index:]
        app_path_parts = tuple(app_path_parts_end_to_start[::-1])
    except ValueError as error:
        msg = f"The '{app_dir}' application project directory is missing."
        raise FileNotFoundError(msg) from error
    else:
        return app_path_parts
