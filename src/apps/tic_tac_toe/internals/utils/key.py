"""Provides utilities to manage keys in the Tic Tac Toe application."""

from os import urandom

from cryptography.hazmat.primitives.asymmetric.dh import DHPrivateKey
from cryptography.hazmat.primitives.asymmetric.dsa import DSAPrivateKey
from cryptography.hazmat.primitives.asymmetric.ec import (
    SECP256K1,
    SECP256R1,
    SECP384R1,
    SECP521R1,
    EllipticCurve,
    EllipticCurvePrivateKey,
)
from cryptography.hazmat.primitives.asymmetric.ec import (
    generate_private_key as generate_ec_private_key,
)
from cryptography.hazmat.primitives.asymmetric.ed448 import Ed448PrivateKey
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.rsa import (
    RSAPrivateKey,
)
from cryptography.hazmat.primitives.asymmetric.rsa import (
    generate_private_key as generate_rs_private_key,
)
from cryptography.hazmat.primitives.asymmetric.x448 import X448PrivateKey
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    NoEncryption,
    PrivateFormat,
    PublicFormat,
    load_der_private_key,
    load_pem_private_key,
    load_ssh_private_key,
)
from tic_tac_toe.internals.adapters.consts.data import Encoding as DataEncoding
from tic_tac_toe.internals.core.consts.key import EdCurve, EllipticCurveAlgorithm
from tic_tac_toe.internals.utils.file import (
    get_cwd_posix_path,
    is_file_exists,
    read_file_content,
    write_to_file,
)
from tic_tac_toe.internals.utils.mapper import KeyAlgorithm

type PrivateKey = (
    DHPrivateKey
    | Ed25519PrivateKey
    | Ed448PrivateKey
    | RSAPrivateKey
    | DSAPrivateKey
    | EllipticCurvePrivateKey
    | X25519PrivateKey
    | X448PrivateKey
)


def read_or_create_key_pair(
    private_key_name: str,
    public_key_name: str,
    algorithm: KeyAlgorithm,
    encoding: Encoding = Encoding.PEM,
    key_format: PrivateFormat = PrivateFormat.PKCS8,
    /,
) -> tuple[str, str] | tuple[str, None]:
    """
    Read or create a key pair.

    Args:
        private_key_name (str): Name of the private key file.
        public_key_name (str): Name of the public key file.
        algorithm (KeyAlgorithm): Key generation algorithm.
        encoding (Encoding): Key encoding (default: Privacy-Enhanced Mail or PEM).
        key_format (PrivateFormat): Key format (default: PKCS8).

    Returns:
        tuple[str, str]: Private key content and public key content \
            (if the key is not used for symmetric encryption).
    """
    private_key_path = get_cwd_posix_path(private_key_name)
    public_key_path = get_cwd_posix_path(public_key_name)

    private_key_content = _read_or_create_private_key_content(
        private_key_path, algorithm, encoding, key_format
    )

    if algorithm in KeyAlgorithm.get_symmetric_algorithms():
        return private_key_content, None

    public_key_content = _read_or_create_public_key_content(
        public_key_path, private_key_content
    )

    return private_key_content, public_key_content


def _read_or_create_private_key_content(
    private_key_path: str,
    algorithm: KeyAlgorithm,
    encoding: Encoding = Encoding.PEM,
    key_format: PrivateFormat = PrivateFormat.PKCS8,
    /,
) -> str:
    """
    Read or create a private key.

    Args:
        private_key_path (str): Path to the private key file.
        algorithm (KeyAlgorithm): Key generation algorithm.
        encoding (Encoding): Key encoding (default: Privacy-Enhanced Mail or PEM).
        key_format (PrivateFormat): Key format (default: PKCS8).

    Returns:
        str: Private key content.
    """
    if is_file_exists(private_key_path):
        return read_file_content(private_key_path)

    private_key_content = _gen_private_key_content(algorithm, encoding, key_format)
    write_to_file(private_key_content, private_key_path)

    return private_key_content


def _read_or_create_public_key_content(
    public_key_path: str, private_key_content: str, /
) -> str:
    """
    Read or create a public key.

    Args:
        public_key_path (str): Path to the public key file.
        private_key_content (str): Private key content to generate the public key \
            (if file does not exist).

    Returns:
        str: Public key content.
    """
    if is_file_exists(public_key_path):
        return read_file_content(public_key_path)

    public_key_content = _gen_public_key_content(private_key_content)
    write_to_file(public_key_content, public_key_path)

    return public_key_content


def _gen_public_key_content(
    private_key_content: str | bytes, encoding: Encoding = Encoding.PEM, /
) -> str:
    """
    Generate a public key content from a private key content.

    Args:
        private_key_content (str): Private key content.
        encoding (Encoding): Key encoding.

    Returns:
        str: Public key content.
    """
    is_private_key_content_is_str = isinstance(private_key_content, str)
    private_key_in_bytes = (
        bytes(private_key_content, encoding=DataEncoding.UTF_8)
        if is_private_key_content_is_str
        else private_key_content
    )

    private_key = _load_private_key(private_key_in_bytes, encoding)
    public_key = private_key.public_key()
    serialized_public_key = public_key.public_bytes(
        encoding=encoding, format=PublicFormat.SubjectPublicKeyInfo
    )

    return serialized_public_key.decode(DataEncoding.UTF_8)


def _load_private_key(
    private_key_content: str | bytes,
    encoding: Encoding = Encoding.PEM,
    password: bytes | None = None,
    /,
) -> PrivateKey:
    """
    Load a private key from content.

    Args:
        private_key_content (str | bytes): Private key content.
        encoding (Encoding): Key encoding.
        password (bytes | None): Key password.

    Returns:
        PrivateKey: Private key.
    """
    is_private_key_content_is_str = isinstance(private_key_content, str)
    data_buffer = (
        bytes(private_key_content, encoding=DataEncoding.UTF_8)
        if is_private_key_content_is_str
        else private_key_content
    )

    match encoding:
        case Encoding.PEM:
            return load_pem_private_key(data_buffer, password=password)
        case Encoding.DER:
            return load_der_private_key(data_buffer, password=password)
        case Encoding.OpenSSH:
            return load_ssh_private_key(data_buffer, password=password)
        case _:
            msg = f"Private key loading for encoding '{encoding}' is not supported."
            raise ValueError(msg)


def _gen_private_key_content(
    algorithm: KeyAlgorithm,
    encoding: Encoding = Encoding.PEM,
    key_format: PrivateFormat = PrivateFormat.PKCS8,
    /,
) -> str:
    """
    Generate a private key content.

    Args:
        algorithm (KeyAlgorithm): Key generation algorithm.
        encoding (Encoding): Key encoding (default: Privacy-Enhanced Mail or PEM).
        key_format (PrivateFormat): Key format (default: PKCS8).

    Returns:
        str: Generated private key content.
    """
    match algorithm:
        case KeyAlgorithm.HS256 | KeyAlgorithm.HS384 | KeyAlgorithm.HS512:
            bits = int(algorithm.value[-3:])
            return _gen_hs_private_key_content(bits)
        case (
            KeyAlgorithm.RS256
            | KeyAlgorithm.RS384
            | KeyAlgorithm.RS512
            | KeyAlgorithm.PS256
            | KeyAlgorithm.PS384
            | KeyAlgorithm.PS512
        ):
            # PS reuse RSA key pair, only the padding scheme changes when signing data
            return _gen_rs_private_key_content(2048, encoding, key_format)
        case (
            KeyAlgorithm.ES256
            | KeyAlgorithm.ES256K
            | KeyAlgorithm.ES384
            | KeyAlgorithm.ES512
        ):
            curve = _get_elliptic_curve(algorithm)
            return _gen_es_private_key_content(curve, encoding, key_format)
        case KeyAlgorithm.EDDSA:
            return _gen_ed_private_key_content("Ed25519", encoding, key_format)
        case _:
            msg = f"Private key generation for algorithm '{algorithm}' is not supported."
            raise ValueError(msg)


def _gen_hs_private_key_content(key_length_in_bits: int = 256, /) -> str:
    """
    Generate a HS* symmetric key.

    Hash-based Message Authentication Code (HMAC)

    - HS256 - HMAC using SHA-256 hash algorithm (default)
    - HS384 - HMAC using SHA-384 hash algorithm
    - HS512 - HMAC using SHA-512 hash algorithm

    Args:
        key_length_in_bits (int): Key length (size) in bits. \
            HMAC secret length (bits) must match the SHA hash width.

    Returns:
        str: Generated HS* symmetric key.
    """
    key_size_in_bytes = key_length_in_bits // 8
    key_bytes = urandom(key_size_in_bytes)
    return key_bytes.hex()


def _gen_rs_private_key_content(
    key_size_in_bits: int = 2048,
    encoding: Encoding = Encoding.PEM,
    key_format: PrivateFormat = PrivateFormat.PKCS8,
    /,
) -> str:
    """
    Generate a RS* private key.

    Rivest-Shamir-Adleman (RSA)

    - RS256 - RSASSA-PKCS1-v1_5 signature algorithm using SHA-256 hash algorithm
    - RS384 - RSASSA-PKCS1-v1_5 signature algorithm using SHA-384 hash algorithm
    - RS512 - RSASSA-PKCS1-v1_5 signature algorithm using SHA-512 hash algorithm

    Args:
        key_size_in_bits (int): Key size in bits. \
            RSA key size is independent of the SHA hash length. \
            SHA length (256/384/512) only affects \
            how much data is hashed before RSA signs.
        encoding (Encoding): Key encoding (default: Privacy-Enhanced Mail or PEM).
        key_format (PrivateFormat): Key format (default: PKCS8).

    Returns:
        str: Generated RS* private key.
    """
    key = generate_rs_private_key(
        # Mathematical property of the key generation (should always use 65537)
        # https://www.daemonology.net/blog/2009-06-11-cryptographic-right-answers.html#:~:text=Asymmetric%20encryption
        public_exponent=65537,
        key_size=key_size_in_bits,
    )

    serialized_key = key.private_bytes(
        encoding=encoding,
        format=key_format,
        encryption_algorithm=NoEncryption(),
    )

    return serialized_key.decode(DataEncoding.UTF_8)


def _gen_es_private_key_content(
    curve: EllipticCurve,
    encoding: Encoding = Encoding.PEM,
    key_format: PrivateFormat = PrivateFormat.PKCS8,
    /,
) -> str:
    """
    Generate an ES* private key.

    Elliptic Curve Digital Signature Algorithm (ECDSA)

    - ES256 - ECDSA signature algorithm using SHA-256 hash algorithm
    - ES256K - ECDSA signature algorithm with secp256k1 curve using SHA-256 hash algorithm
    - ES384 - ECDSA signature algorithm using SHA-384 hash algorithm
    - ES512 - ECDSA signature algorithm using SHA-512 hash algorithm

    Args:
        curve (EllipticCurve): Elliptic curve.
        encoding (Encoding): Key encoding (default: Privacy-Enhanced Mail or PEM).
        key_format (PrivateFormat): Key format (default: PKCS8).

    Returns:
        str: Generated ES* private key.
    """
    key = generate_ec_private_key(curve)

    serialized_key = key.private_bytes(
        encoding=encoding,
        format=key_format,
        encryption_algorithm=NoEncryption(),
    )

    return serialized_key.decode(DataEncoding.UTF_8)


def _get_elliptic_curve(algorithm: EllipticCurveAlgorithm, /) -> EllipticCurve:
    """
    Get an elliptic curve.

    Args:
        algorithm (EllipticCurveAlgorithm): Elliptic curve algorithm.

    Returns:
        EllipticCurve: Elliptic curve.
    """
    match algorithm:
        case KeyAlgorithm.ES256:
            return SECP256R1()
        case KeyAlgorithm.ES256K:
            return SECP256K1()
        case KeyAlgorithm.ES384:
            return SECP384R1()
        case KeyAlgorithm.ES512:
            return SECP521R1()
        case _:
            msg = f"Elliptic curve for algorithm: '{algorithm}' is not supported."
            raise ValueError(msg)


def _gen_ed_private_key_content(
    curve: EdCurve = "Ed25519",
    encoding: Encoding = Encoding.PEM,
    key_format: PrivateFormat = PrivateFormat.PKCS8,
    /,
) -> str:
    """
    Generate an Ed* private key.

    Edwards Curve Digital Signature Algorithm (EdDSA)

    - EdDSA - Both Ed25519 signature using SHA-512 and Ed448 signature using SHA-3 \
        are supported. Ed25519 and Ed448 provide 128-bit \
        and 224-bit security respectively.

    Returns:
        str: Generated ED* private key.
    """
    key: Ed25519PrivateKey | Ed448PrivateKey
    match curve:
        case "Ed25519":
            key = Ed25519PrivateKey.generate()
        case "Ed448":
            key = Ed448PrivateKey.generate()
        case _:
            msg = f"Edwards curve for curve: '{curve}' is not supported."
            raise ValueError(msg)

    serialized_key = key.private_bytes(
        encoding=encoding,
        format=key_format,
        encryption_algorithm=NoEncryption(),
    )

    return serialized_key.decode(DataEncoding.UTF_8)
