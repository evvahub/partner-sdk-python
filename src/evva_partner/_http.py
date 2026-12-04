"""HTTP send loop shared by the sync and the async client.

The decision of what to do with one attempt (return, re-authenticate, retry after a delay, raise) is a pure
function, :func:`classify_response` / :func:`classify_exception`; the two loops below differ only in how they
sleep and await. Nothing in this module logs a header, a body or a full URL.
"""

from __future__ import annotations

import asyncio
import logging
import random
import time
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any, Literal

import httpx

from . import contract
from ._version import __version__
from .errors import ApiError, EvvaError, NetworkError, error_from_response
from .redaction import redact_text, redact_url
from .retry import RetryPolicy, is_retryable_status, parse_retry_after, retry_delay

logger = logging.getLogger("evva_partner")

SDK_USER_AGENT = f"evva-partner-sdk-python/{__version__}"
_MAX_ERROR_TEXT = 512


def user_agent(extra: str | None = None) -> str:
    return SDK_USER_AGENT if not extra else f"{SDK_USER_AGENT} {extra}"


def new_request_id() -> str:
    """A fresh ``X-Request-Id``: a UUID v4, one per LOGICAL call and reused by every retry of it (the same
    rule as the TypeScript SDK), so the server's logs tie the attempts of one call together."""
    return str(uuid.uuid4())


def new_idempotency_key() -> str:
    """A fresh ``Idempotency-Key``: UUID v4, one per LOGICAL call, reused by every retry of it."""
    return str(uuid.uuid4())


def validate_request_id(value: str) -> str:
    if not contract.REQUEST_ID_PATTERN.match(value):
        raise ValueError("request id must match [A-Za-z0-9._-]{1,128}")
    return value


def note_deprecation(response: httpx.Response, method: str, path: str, warned: set[str]) -> None:
    """A4: a deprecated operation answers ``Deprecation`` (RFC 9745) / ``Sunset`` (RFC 8594) — warn once per
    operation (the same rule as the TypeScript and Go SDKs)."""
    deprecation = response.headers.get(contract.H_DEPRECATION)
    key = f"{method.upper()} {path}"
    if deprecation is None or key in warned:
        return
    warned.add(key)
    logger.warning(
        "the API marked this operation deprecated: %s (Deprecation: %s, Sunset: %s)",
        key,
        deprecation,
        response.headers.get(contract.H_SUNSET),
    )


def decode_json(response: httpx.Response) -> Any:
    """The JSON body, ``None`` when empty, or a bounded, redacted text for a non-JSON error body."""
    if not response.content:
        return None
    try:
        return response.json()
    except ValueError:
        if response.is_success:
            raise ApiError(
                "the API returned a non-JSON success body",
                status=response.status_code,
                code="INVALID_RESPONSE",
                request_id=response.headers.get(contract.H_REQUEST_ID),
            ) from None
        return redact_text(response.text[:_MAX_ERROR_TEXT])


Action = Literal["return", "reauth", "retry", "raise"]


@dataclass(frozen=True)
class Decision:
    action: Action
    delay: float = 0.0
    error: EvvaError | None = None


def classify_response(
    response: httpx.Response,
    *,
    policy: RetryPolicy,
    attempt: int,
    retry_eligible: bool,
    can_reauth: bool,
    token_endpoint: bool,
    rng: random.Random | None,
) -> Decision:
    if response.is_success:
        return Decision("return")
    retry_after = parse_retry_after(response.headers.get(contract.H_RETRY_AFTER))
    error = error_from_response(
        response.status_code,
        decode_json(response),
        header_request_id=response.headers.get(contract.H_REQUEST_ID),
        retry_after=retry_after,
        token_endpoint=token_endpoint,
    )
    # A 401 from a resource route means the request was refused before it ran, so resending it with a
    # fresh token cannot repeat a side effect, whatever the method. Done once per call.
    # Decision (shared with the TypeScript SDK): ANY 401 triggers the one re-authentication, because the
    # application 401 shape is not fixed yet (today partner routes answer {code: "UNAUTHORIZED"}).
    # Note: narrow it to `WWW-Authenticate: Bearer error="invalid_token"` (or a dedicated error code) once
    #   the API defines one — in every SDK at once.
    if response.status_code == 401 and can_reauth:
        return Decision("reauth", error=error)
    if (
        retry_eligible
        and attempt < policy.max_attempts
        and is_retryable_status(policy, response.status_code, error.code)
    ):
        delay = retry_delay(policy, attempt, retry_after, rng)
        if delay is not None:
            return Decision("retry", delay=delay, error=error)
    return Decision("raise", error=error)


def classify_exception(
    exc: httpx.HTTPError,
    *,
    policy: RetryPolicy,
    attempt: int,
    retry_eligible: bool,
    request_id: str | None,
    rng: random.Random | None,
) -> Decision:
    timeout = isinstance(exc, httpx.TimeoutException)
    error = NetworkError(
        f"{type(exc).__name__}: {redact_text(str(exc))[:_MAX_ERROR_TEXT]}",
        request_id=request_id,
        timeout=timeout,
    )
    if retry_eligible and policy.retry_network_errors and attempt < policy.max_attempts:
        return Decision("retry", delay=policy.backoff(attempt, rng), error=error)
    return Decision("raise", error=error)


def _error_of(decision: Decision) -> EvvaError:
    return decision.error if decision.error is not None else EvvaError("request failed")


def _log_retry(request: httpx.Request, decision: Decision, attempt: int, policy: RetryPolicy) -> None:
    if logger.isEnabledFor(logging.INFO):
        logger.info(
            "evva_partner: retrying %s %s in %.3fs (attempt %d/%d): %s",
            request.method,
            redact_url(str(request.url)),
            decision.delay,
            attempt + 1,
            policy.max_attempts,
            redact_text(str(decision.error)),
        )


def send_with_retry(
    client: httpx.Client,
    build: Callable[[], httpx.Request],
    *,
    policy: RetryPolicy,
    retry_eligible: bool,
    request_id: str | None = None,
    reauth: Callable[[], None] | None = None,
    token_endpoint: bool = False,
    sleep: Callable[[float], None] = time.sleep,
    rng: random.Random | None = None,
) -> httpx.Response:
    """Send ``build()`` until it succeeds, retrying only within ``policy`` and only if ``retry_eligible``."""
    attempt = 0
    reauthed = False
    while True:
        attempt += 1
        request = build()
        try:
            response = client.send(request)
        except httpx.HTTPError as exc:
            decision = classify_exception(
                exc,
                policy=policy,
                attempt=attempt,
                retry_eligible=retry_eligible,
                request_id=request_id,
                rng=rng,
            )
            if decision.action == "retry":
                _log_retry(request, decision, attempt, policy)
                sleep(decision.delay)
                continue
            raise _error_of(decision) from exc
        decision = classify_response(
            response,
            policy=policy,
            attempt=attempt,
            retry_eligible=retry_eligible,
            can_reauth=reauth is not None and not reauthed,
            token_endpoint=token_endpoint,
            rng=rng,
        )
        if decision.action == "return":
            return response
        response.close()
        if decision.action == "reauth" and reauth is not None:
            reauthed = True
            attempt -= 1
            reauth()
            continue
        if decision.action == "retry":
            _log_retry(request, decision, attempt, policy)
            sleep(decision.delay)
            continue
        raise _error_of(decision)


async def async_send_with_retry(
    client: httpx.AsyncClient,
    build: Callable[[], Awaitable[httpx.Request]],
    *,
    policy: RetryPolicy,
    retry_eligible: bool,
    request_id: str | None = None,
    reauth: Callable[[], Awaitable[None]] | None = None,
    token_endpoint: bool = False,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    rng: random.Random | None = None,
) -> httpx.Response:
    """The async twin of :func:`send_with_retry`, with identical decisions."""
    attempt = 0
    reauthed = False
    while True:
        attempt += 1
        request = await build()
        try:
            response = await client.send(request)
        except httpx.HTTPError as exc:
            decision = classify_exception(
                exc,
                policy=policy,
                attempt=attempt,
                retry_eligible=retry_eligible,
                request_id=request_id,
                rng=rng,
            )
            if decision.action == "retry":
                _log_retry(request, decision, attempt, policy)
                await sleep(decision.delay)
                continue
            raise _error_of(decision) from exc
        decision = classify_response(
            response,
            policy=policy,
            attempt=attempt,
            retry_eligible=retry_eligible,
            can_reauth=reauth is not None and not reauthed,
            token_endpoint=token_endpoint,
            rng=rng,
        )
        if decision.action == "return":
            return response
        await response.aclose()
        if decision.action == "reauth" and reauth is not None:
            reauthed = True
            attempt -= 1
            await reauth()
            continue
        if decision.action == "retry":
            _log_retry(request, decision, attempt, policy)
            await sleep(decision.delay)
            continue
        raise _error_of(decision)
