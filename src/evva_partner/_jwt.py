"""Compact JWS signing for ``private_key_jwt`` client assertions (RFC 7523 section 2.2, RFC 7515).

Only what the token endpoint needs: RS256 (RSASSA-PKCS1-v1_5 / SHA-256) and ES256 (ECDSA P-256 / SHA-256,
raw ``r || s`` signature as JWS requires, not DER). Signing is delegated to ``cryptography``; this module
only builds the header and claims and encodes them.

``cryptography`` is an optional dependency (``pip install evva-partner[jwt]``) imported lazily, so a
client_secret integration never needs it.
"""

from __future__ import annotations

import base64
import json
import secrets
from typing import TYPE_CHECKING, Any, Literal

from .errors import ConfigurationError

if TYPE_CHECKING:
    from cryptography.hazmat.primitives.asymmetric.types import PrivateKeyTypes

Algorithm = Literal["RS256", "ES256"]
SUPPORTED_ALGORITHMS: tuple[Algorithm, ...] = ("RS256", "ES256")
_ES256_COORDINATE_BYTES = 32
_MIN_RSA_BITS = 2048


def _require_cryptography() -> None:
    try:
        import cryptography  # noqa: F401
    except ImportError as exc:  # pragma: no cover - exercised only without the extra installed
        raise ConfigurationError(
            "private_key_jwt needs the 'cryptography' package: pip install 'evva-partner[jwt]'"
        ) from exc


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def load_private_key(key: Any, password: bytes | None = None) -> PrivateKeyTypes:
    """Accept a PEM (``str``/``bytes``) or an already-loaded ``cryptography`` private key."""
    _require_cryptography()
    from cryptography.hazmat.primitives.asymmetric import ec, rsa
    from cryptography.hazmat.primitives.serialization import load_pem_private_key

    if isinstance(key, (rsa.RSAPrivateKey, ec.EllipticCurvePrivateKey)):
        return key
    if isinstance(key, str):
        key = key.encode("utf-8")
    if not isinstance(key, bytes):
        raise ConfigurationError("private key must be PEM text/bytes or a cryptography private key")
    try:
        return load_pem_private_key(key, password=password)
    except (ValueError, TypeError) as exc:
        # Never echo the key material: the message names the failure, not the input.
        raise ConfigurationError(
            "could not load the private key (expected a PEM private key, with its password if encrypted)"
        ) from exc


def check_key_matches(key: PrivateKeyTypes, algorithm: str) -> None:
    from cryptography.hazmat.primitives.asymmetric import ec, rsa

    if algorithm == "RS256":
        if not isinstance(key, rsa.RSAPrivateKey):
            raise ConfigurationError("RS256 requires an RSA private key")
        if key.key_size < _MIN_RSA_BITS:
            raise ConfigurationError(f"RS256 requires an RSA key of at least {_MIN_RSA_BITS} bits")
    elif algorithm == "ES256":
        if not isinstance(key, ec.EllipticCurvePrivateKey) or not isinstance(key.curve, ec.SECP256R1):
            raise ConfigurationError("ES256 requires an EC private key on curve P-256 (secp256r1)")
    else:
        raise ConfigurationError(f"unsupported algorithm {algorithm!r}; use one of {SUPPORTED_ALGORITHMS}")


def sign_jws(key: PrivateKeyTypes, algorithm: str, header: dict[str, Any], claims: dict[str, Any]) -> str:
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
    from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature

    signing_input = (
        b64url(json.dumps(header, separators=(",", ":"), sort_keys=True).encode("utf-8"))
        + "."
        + b64url(json.dumps(claims, separators=(",", ":"), sort_keys=True).encode("utf-8"))
    ).encode("ascii")
    check_key_matches(key, algorithm)
    if algorithm == "RS256" and isinstance(key, rsa.RSAPrivateKey):
        signature = key.sign(signing_input, padding.PKCS1v15(), hashes.SHA256())
    elif algorithm == "ES256" and isinstance(key, ec.EllipticCurvePrivateKey):
        r, s = decode_dss_signature(key.sign(signing_input, ec.ECDSA(hashes.SHA256())))
        signature = r.to_bytes(_ES256_COORDINATE_BYTES, "big") + s.to_bytes(_ES256_COORDINATE_BYTES, "big")
    else:  # pragma: no cover - check_key_matches raised already
        raise ConfigurationError(f"unsupported algorithm {algorithm!r}")
    return signing_input.decode("ascii") + "." + b64url(signature)


def build_client_assertion(
    *,
    key: PrivateKeyTypes,
    algorithm: str,
    key_id: str,
    client_id: str,
    audience: str,
    issued_at: int,
    lifetime_seconds: int,
) -> str:
    """A single-use client assertion: ``iss = sub = client_id``, ``aud`` = token URL, random ``jti``."""
    header = {"alg": algorithm, "typ": "JWT", "kid": key_id}
    claims = {
        "iss": client_id,
        "sub": client_id,
        "aud": audience,
        "iat": issued_at,
        "exp": issued_at + lifetime_seconds,
        "jti": secrets.token_urlsafe(24),
    }
    return sign_jws(key, algorithm, header, claims)
