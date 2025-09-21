"""Contains the crypto configurations of the Tic Tac Toe application."""

from argon2 import Parameters, Type
from argon2.profiles import RFC_9106_LOW_MEMORY
from psutil import cpu_count


def get_default_argon2_params() -> Parameters:
    """Get the default Argon2 parameters."""
    physical_cpus = cpu_count(logical=False) or 1
    parallelism = max(1, physical_cpus - 1)

    return Parameters(
        type=Type.ID,
        version=RFC_9106_LOW_MEMORY.version,
        salt_len=16,  # bytes or 128-bit salt
        hash_len=32,  # bytes or 256-bit output
        time_cost=3,  # iterations
        memory_cost=64 * 1024,  # 64 MiB (GPU/ASIC deterrent)
        parallelism=parallelism,
    )
