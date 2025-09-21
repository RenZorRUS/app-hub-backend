"""Contains key constants of the Tic Tac Toe application."""

from enum import StrEnum
from typing import Literal

type EdCurve = Literal["Ed25519", "Ed448"]
type EllipticCurveAlgorithm = Literal[
    KeyAlgorithm.ES256, KeyAlgorithm.ES256K, KeyAlgorithm.ES384, KeyAlgorithm.ES512
]


class KeyAlgorithm(StrEnum):
    """Contains the key algorithms."""

    # Hash-based Message Authentication Code (HMAC)
    HS256 = "HS256"
    HS384 = "HS384"
    HS512 = "HS512"

    # Rivest-Shamir-Adleman (RSA)  # noqa: ERA001
    RS256 = "RS256"
    RS384 = "RS384"
    RS512 = "RS512"

    # RSA Signature Scheme with Probabilistic Signature Scheme (PS)
    # Reuse RSA key pair (same 2048, 3072, or 4096-bit keys)
    PS256 = "PS256"
    PS384 = "PS384"
    PS512 = "PS512"

    # Elliptic Curve Digital Signature Algorithm (ECDSA)
    ES256 = "ES256"
    ES256K = "ES256K"  # Same as ES256 but use secp256k1 curve
    ES384 = "ES384"
    ES512 = "ES512"

    # Edwards Curve Digital Signature Algorithm (EDDSA)
    EDDSA = "EdDSA"

    @staticmethod
    def get_all_algorithms() -> tuple[str, ...]:
        """Get all key algorithms."""
        return tuple(algorithm.value for algorithm in KeyAlgorithm)

    @staticmethod
    def get_symmetric_algorithms() -> tuple[str, ...]:
        """Get all symmetric key algorithms."""
        return (KeyAlgorithm.HS256, KeyAlgorithm.HS384, KeyAlgorithm.HS512)
