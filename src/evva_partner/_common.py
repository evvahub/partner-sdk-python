"""Small pieces shared by the sync and the async client."""

from __future__ import annotations

import hashlib
import ipaddress
from dataclasses import dataclass, field
from typing import Any, cast
from urllib.parse import urlsplit, urlunsplit

from . import contract
from .errors import ConfigurationError, UploadError
from .models import MediaAsset, UploadDescriptor

_LOOPBACK_NAMES = frozenset({"localhost"})


def _is_loopback(host: str | None) -> bool:
    if not host:
        return False
    if host.lower() in _LOOPBACK_NAMES:
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def normalize_base_url(base_url: str, *, allow_insecure_http: bool) -> str:
    """``https://api.<domain>`` without a trailing slash. Plain HTTP only for loopback or when allowed."""
    try:
        parts = urlsplit(base_url)
    except ValueError as exc:
        raise ConfigurationError("base_url is not a valid URL") from exc
    if parts.scheme not in ("https", "http") or not parts.netloc:
        raise ConfigurationError("base_url must be an absolute http(s) URL such as https://api.example.com")
    if parts.query or parts.fragment or parts.username or parts.password:
        raise ConfigurationError("base_url must not carry credentials, a query or a fragment")
    if parts.scheme == "http" and not (allow_insecure_http or _is_loopback(parts.hostname)):
        raise ConfigurationError(
            "refusing to send credentials over plain HTTP; use https (or a loopback host)"
        )
    return urlunsplit((parts.scheme, parts.netloc, parts.path.rstrip("/"), "", ""))


def realtime_url_for(base_url: str) -> str:
    """``wss://<api host>/realtime`` for ``https://<api host>`` (``ws://`` for a loopback http base)."""
    parts = urlsplit(base_url)
    scheme = "wss" if parts.scheme == "https" else "ws"
    return urlunsplit((scheme, parts.netloc, contract.REALTIME_PATH, "", ""))


def check_idempotency_key(key: str) -> str:
    if not contract.IDEMPOTENCY_KEY_PATTERN.match(key):
        raise ValueError("idempotency_key must be 1-128 characters of [A-Za-z0-9_-]")
    return key


def derived_key(key: str, step: str) -> str:
    """A deterministic per-step key derived from one logical call's key (e.g. upload finalize)."""
    # Decision: one caller-visible key per logical upload; each server call in the flow gets its own key
    # derived from it, so re-running the whole upload with the same key replays every step.
    candidate = f"{key}-{step}"
    if len(candidate) <= 128:
        return candidate
    return f"{hashlib.sha256(key.encode('utf-8')).hexdigest()}-{step}"


@dataclass(frozen=True)
class UploadResult:
    """The finalized asset plus what the flow did."""

    asset: MediaAsset
    upload_session_id: str
    replayed: bool
    raw: dict[str, Any] = field(repr=False, default_factory=dict)


def parse_upload_created(body: Any, *, allow_insecure_http: bool) -> tuple[str, UploadDescriptor]:
    if not isinstance(body, dict):
        raise UploadError("upload create returned no JSON object")
    session = body.get(contract.F_UPLOAD_SESSION)
    descriptor = body.get(contract.F_UPLOAD)
    if not isinstance(session, dict) or not isinstance(session.get("id"), str):
        raise UploadError("upload create returned no uploadSession.id")
    if not isinstance(descriptor, dict):
        raise UploadError("upload create returned no upload descriptor")
    method = descriptor.get("method")
    if method == contract.UPLOAD_METHOD_MULTIPART:
        multipart_layout(descriptor)
        return cast("str", session["id"]), cast("UploadDescriptor", descriptor)
    if method != contract.UPLOAD_METHOD_PUT:
        raise UploadError(f"unsupported upload method {method!r} (expected PUT or MULTIPART)")
    url = descriptor.get("url")
    if not isinstance(url, str):
        raise UploadError("upload descriptor has no url")
    check_upload_url(url, allow_insecure_http=allow_insecure_http)
    return cast("str", session["id"]), cast("UploadDescriptor", descriptor)


def check_upload_url(url: str, *, allow_insecure_http: bool) -> str:
    """A presigned storage URL: https only (plain http for loopback or when allowed)."""
    target = urlsplit(url)
    if target.scheme != "https" and not (
        target.scheme == "http" and (allow_insecure_http or _is_loopback(target.hostname))
    ):
        raise UploadError("refusing to upload to a non-https URL")
    return url


def multipart_layout(descriptor: dict[str, Any]) -> tuple[int, int]:
    """``(partSizeBytes, partCount)`` of a MULTIPART descriptor, checked."""
    size, count = descriptor.get("partSizeBytes"), descriptor.get("partCount")
    if not isinstance(size, int) or isinstance(size, bool) or size < 1:
        raise UploadError("MULTIPART descriptor has no valid partSizeBytes")
    if not isinstance(count, int) or isinstance(count, bool) or count < 1:
        raise UploadError("MULTIPART descriptor has no valid partCount")
    return size, count


def signed_part_urls(body: Any, *, allow_insecure_http: bool, now: float) -> dict[int, tuple[str, float]]:
    """``signUploadParts`` -> ``{partNumber: (url, deadline)}`` (deadline = ``now`` + ``expiresInSec``)."""
    parts = body.get("parts") if isinstance(body, dict) else None
    if not isinstance(parts, list):
        raise UploadError("signUploadParts returned no parts")
    out: dict[int, tuple[str, float]] = {}
    for part in parts:
        if not isinstance(part, dict):
            continue
        number, url, ttl = part.get("partNumber"), part.get("url"), part.get("expiresInSec")
        if isinstance(number, int) and isinstance(url, str):
            check_upload_url(url, allow_insecure_http=allow_insecure_http)
            out[number] = (url, now + (float(ttl) if isinstance(ttl, (int, float)) else 60.0))
    return out


def put_headers(descriptor: UploadDescriptor, size_bytes: int) -> dict[str, str]:
    headers = {str(k): str(v) for k, v in (descriptor.get("headers") or {}).items()}
    # Drop anything that would carry our identity to the storage host, and anything we set ourselves.
    for name in list(headers):
        if name.lower() in ("authorization", "cookie", "content-length", "transfer-encoding", "host"):
            del headers[name]
    headers["Content-Length"] = str(size_bytes)
    return headers


def parse_upload_finalized(body: Any, upload_session_id: str) -> UploadResult:
    if not isinstance(body, dict) or not isinstance(body.get(contract.F_ASSET), dict):
        raise UploadError("upload finalize returned no asset")
    return UploadResult(
        asset=cast("MediaAsset", body[contract.F_ASSET]),
        upload_session_id=upload_session_id,
        replayed=bool(body.get(contract.F_REPLAYED, False)),
        raw=cast("dict[str, Any]", body),
    )
