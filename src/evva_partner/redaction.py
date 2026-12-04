"""Redaction: secrets and tokens never reach a log line, a ``repr`` or an exception message.

Use :func:`redact_text` on any free text before logging it, :func:`redact_headers` on header mappings and
:class:`Secret` to hold a credential so that printing a config object cannot leak it.
"""

from __future__ import annotations

import hmac
import re
from collections.abc import Iterable, Mapping
from typing import Final
from urllib.parse import urlsplit, urlunsplit

REDACTED: Final = "[REDACTED]"

#: Headers whose values are always secret.
SENSITIVE_HEADERS: Final = frozenset(
    {
        "authorization",
        "proxy-authorization",
        "cookie",
        "set-cookie",
        "x-api-key",
        "webhook-signature",
    }
)

_PATTERNS: Final[tuple[tuple[re.Pattern[str], str], ...]] = (
    # Application access tokens, whatever follows the typed prefix.
    (re.compile(r"evpa_(?:live|test)_[A-Za-z0-9._~+/=-]+"), REDACTED),
    # Standard Webhooks secrets.
    (re.compile(r"whsec_[A-Za-z0-9+/=_-]+"), REDACTED),
    # Any bearer / basic credential in free text.
    (re.compile(r"(?i)\b(bearer|basic)\s+[A-Za-z0-9._~+/=-]+"), r"\1 " + REDACTED),
    # Form fields that carry secrets.
    (
        re.compile(r"(?i)\b(client_secret|client_assertion|access_token|refresh_token|token)=[^&\s]+"),
        r"\1=" + REDACTED,
    ),
    # A compact JWS (three base64url segments) such as a client assertion.
    (re.compile(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+"), REDACTED),
    # PEM private keys.
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"), REDACTED),
)


def redact_text(text: str, extra_secrets: Iterable[str] = ()) -> str:
    """Return ``text`` with every recognisable credential replaced by ``[REDACTED]``."""
    out = text
    for secret in extra_secrets:
        if secret:
            out = out.replace(secret, REDACTED)
    for pattern, replacement in _PATTERNS:
        out = pattern.sub(replacement, out)
    return out


def redact_headers(headers: Mapping[str, str]) -> dict[str, str]:
    """Copy of ``headers`` with sensitive values replaced."""
    return {k: (REDACTED if k.lower() in SENSITIVE_HEADERS else redact_text(v)) for k, v in headers.items()}


def redact_url(url: str) -> str:
    """Drop the query string and fragment (presigned URLs carry their signature there)."""
    try:
        parts = urlsplit(url)
    except ValueError:
        return REDACTED
    if parts.query or parts.fragment:
        return urlunsplit((parts.scheme, parts.netloc, parts.path, REDACTED if parts.query else "", ""))
    return url


class Secret:
    """A credential holder whose ``repr``/``str`` never reveal the value. Call :meth:`reveal` to use it."""

    __slots__ = ("_value",)

    def __init__(self, value: str) -> None:
        if not isinstance(value, str) or not value:
            raise ValueError("secret must be a non-empty string")
        self._value = value

    def reveal(self) -> str:
        return self._value

    def __repr__(self) -> str:
        return f"Secret({REDACTED})"

    __str__ = __repr__

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Secret) and hmac.compare_digest(self._value, other._value)

    def __hash__(self) -> int:
        return hash(("Secret", len(self._value)))
