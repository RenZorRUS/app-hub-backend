"""Logic for mapping values."""

from math import isnan as is_nan

from tic_tac_toe.internals.core.consts.key import KeyAlgorithm

type Number = int | float


def map_to_token_signing_algorithm(env_signing_algorithm: str, /) -> KeyAlgorithm:
    """
    Map environment value to token signing algorithm.

    Args:
        env_signing_algorithm (str): Environment value.

    Returns:
        TokenSigningAlgorithm: Token signing algorithm.
    """
    try:
        algorithm = KeyAlgorithm[env_signing_algorithm.upper()]
    except KeyError as error:
        algorithms = KeyAlgorithm.get_all_algorithms()
        valid_algorithms = ", ".join(algorithms)
        msg = (
            f"Token signing algorithm '{env_signing_algorithm}' is not supported. "
            f"Supported algorithms are: '{valid_algorithms}'."
        )
        raise ValueError(msg) from error
    else:
        return algorithm


def map_to_positive_int(value: str) -> int:
    """
    Map string value to positive integer.

    Args:
        value (str): String value.

    Returns:
        int: Positive integer.
    """
    try:
        number = int(value)
        validate_positive_number(number)
    except ValueError as error:
        msg = f"Expected a positive integer, got: {value}"
        raise ValueError(msg) from error
    else:
        return number


def validate_positive_number(number: Number) -> None:
    """
    Validate positive number.

    Args:
        number (T): Number to validate.

    Raises:
        ValueError: Non-positive number.
    """
    is_nan_float = isinstance(number, float) and is_nan(number)

    if number <= 0 or is_nan_float:
        msg = f"Expected a positive number, got: {number!r}."
        raise ValueError(msg)
