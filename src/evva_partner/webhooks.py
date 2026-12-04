"""Webhook verification — Standard Webhooks.

The sender signs ``"{webhook-id}.{webhook-timestamp}.{raw body}"`` with HMAC-SHA256 under the endpoint secret
and sends ``webhook-signature: v1,<base64 signature>`` — several space-separated signatures while a secret is
being rotated. Verification here:

* reads the three headers case-insensitively;
* refuses a timestamp more than 5 minutes (``tolerance_seconds``) away from now, in either direction, so a
  captured request cannot be replayed later;
* accepts the request if ANY ``v1`` signature matches ANY configured secret (rotation: configure the old and
  the new secret until the old one is retired), comparing in constant time;
* never includes a secret or signature in an error message.

Always verify the RAW body bytes exactly as received — not a re-serialised JSON object.

``webhook-id`` IS the event's ``eventId`` — stable across retries and manual replays, and the id the durable
feed and realtime carry; :func:`verify_webhook` refuses a body whose ``eventId`` differs
(``invalid_payload``). During a rotation's overlap EVVA signs with the active AND the retired secret
(newest first), so a receiver holding either verifies.

:class:`WebhookHandler` (sync: Flask, Django) and :class:`AsyncWebhookHandler` (FastAPI, Starlette, aiohttp)
add the deduplication and pick the status to answer::

    handler = WebhookHandler([os.environ["EVVA_WEBHOOK_SECRET"]], on_event=enqueue, dedup=store)
    result = handler.handle(request_body, request_headers)  # -> respond result.status

Delivery semantics (the same stable ``eventId``, idempotency and deduplication in every official SDK):

* AT-LEAST-ONCE (asyncapi ``webhookEndpoint``). A delivery not answered 2xx is retried — up to 12
  attempts within 24 h per cycle with exponential backoff and full jitter, a ``Retry-After`` on
  your 429/503 honoured up to the configured ceiling (1 h by default) — then dead-lettered; agency staff can
  replay it. 429, 5xx, timeouts and connection failures are retried; 410 and any other 4xx are terminal for
  the event. Hence: a duplicate answers 204, your own failure 500. Answer within the response timeout (10 s by
  default; bodies are at most 64 KiB). Access is re-checked before EVERY attempt: an event the application may
  no longer see is not sent.
* AN ENDPOINT THAT KEEPS FAILING is not a quota matter: a breaker opens, the agency is notified after 6
  h (critical after 24 h) and the endpoint is ``DISABLED_FAILING`` after 72 h; recovery is probed, then
  slow-started — never the whole backlog at once. Events beyond an endpoint's queue wait in the 7-day durable
  journal.
* ONE ENDPOINT, ALL CREATORS. An endpoint receives the events of every creator the application is granted;
  each envelope names its ``creator_id`` — route on it.
* ORDER. Webhooks promise no order: deliveries are concurrent and a retry or replay can land after a later
  event. Deduplicate by ``event_id``; where strict order matters, read the event feed, whose order is the same
  on every read and replay. Never order by ``occurred_at`` alone.
* ONE EVENT, ONE ID. Share ONE durable :class:`~evva_partner.events.stores.DedupStore` between the webhook
  handler and the feed consumer and an event is handled once whichever transport brings it first.
"""

from __future__ import annotations

import asyncio
import base64
import binascii
import hashlib
import hmac
import inspect
import json
import threading
import time
from collections.abc import AsyncIterator, Awaitable, Callable, Iterable, Iterator, Mapping
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Final

from . import contract
from .errors import WebhookVerificationError
from .events.model import Event, EventParseError, parse_event
from .events.stores import DEFAULT_DEDUP_TTL_SECONDS, AnyDedupStore, DedupStore, InMemoryDedupStore


def decode_secret(secret: str) -> bytes:
    """``whsec_<base64>`` -> key bytes.

    The grammar every official SDK shares (pinned by the shared webhook test vectors): surrounding whitespace
    is ignored, the ``whsec_`` prefix is optional, the rest is padded standard base64, and the key is at least
    :data:`~evva_partner.contract.WEBHOOK_MIN_SECRET_BYTES` bytes (Python used to accept any non-empty key).
    """
    text = secret.strip()
    if text.startswith(contract.WEBHOOK_SECRET_PREFIX):
        text = text[len(contract.WEBHOOK_SECRET_PREFIX) :]
    try:
        key = base64.b64decode(text, validate=True)
    except (binascii.Error, ValueError):
        raise WebhookVerificationError(
            "webhook secret is not valid base64 (expected whsec_<base64>)", reason="invalid_secret"
        ) from None
    if len(key) < contract.WEBHOOK_MIN_SECRET_BYTES:
        raise WebhookVerificationError("webhook secret is empty or too short", reason="invalid_secret")
    return key


def _header(headers: Mapping[str, str], name: str) -> str:
    for key, value in headers.items():
        if key.lower() == name:
            return value
    raise WebhookVerificationError(f"missing {name} header", reason="missing_headers")


def sign(secret: str, msg_id: str, timestamp: int, body: bytes | str) -> str:
    """The ``v1,<base64>`` signature for one message (for tests and for building a sender)."""
    payload = body.encode("utf-8") if isinstance(body, str) else body
    content = f"{msg_id}.{timestamp}.".encode() + payload
    digest = hmac.new(decode_secret(secret), content, hashlib.sha256).digest()
    return f"{contract.WEBHOOK_SIGNATURE_VERSION},{base64.b64encode(digest).decode('ascii')}"


def verify_signature(
    body: bytes | str,
    headers: Mapping[str, str],
    secrets: str | Iterable[str],
    *,
    tolerance_seconds: int = contract.WEBHOOK_TOLERANCE_SECONDS,
    now: float | None = None,
) -> str:
    """Verify and return the ``webhook-id``. Raises :class:`WebhookVerificationError` on any failure."""
    msg_id = _header(headers, contract.WEBHOOK_ID_HEADER)
    raw_timestamp = _header(headers, contract.WEBHOOK_TIMESTAMP_HEADER)
    signature_header = _header(headers, contract.WEBHOOK_SIGNATURE_HEADER)
    if not msg_id or not signature_header:
        raise WebhookVerificationError(
            "empty webhook-id or webhook-signature header", reason="missing_headers"
        )
    # Shared grammar: digits only after trimming (``int()`` alone accepted "+1", "1_000" and 13-digit
    # milliseconds).
    # The signed content below uses the canonical integer, never the header text.
    if not contract.WEBHOOK_TIMESTAMP_PATTERN.match(raw_timestamp.strip()):
        raise WebhookVerificationError("webhook-timestamp is not integer seconds", reason="invalid_timestamp")
    timestamp = int(raw_timestamp.strip())
    current = time.time() if now is None else now
    if timestamp < current - tolerance_seconds:
        raise WebhookVerificationError("webhook timestamp is too old", reason="timestamp_too_old")
    if timestamp > current + tolerance_seconds:
        raise WebhookVerificationError(
            "webhook timestamp is too far in the future", reason="timestamp_too_new"
        )

    keys = [decode_secret(s) for s in ([secrets] if isinstance(secrets, str) else list(secrets))]
    if not keys:
        raise WebhookVerificationError("no webhook secret configured", reason="invalid_secret")
    payload = body.encode("utf-8") if isinstance(body, str) else body
    content = f"{msg_id}.{timestamp}.".encode() + payload
    expected = [hmac.new(key, content, hashlib.sha256).digest() for key in keys]

    for candidate in signature_header.split():
        version, sep, encoded = candidate.partition(",")
        if not sep or version != contract.WEBHOOK_SIGNATURE_VERSION:
            continue
        try:
            provided = base64.b64decode(encoded, validate=True)
        except (binascii.Error, ValueError):
            continue
        # compare_digest against EVERY key, without short-circuiting on the first match.
        matched = False
        for digest in expected:
            matched = hmac.compare_digest(provided, digest) or matched
        if matched:
            return msg_id
    raise WebhookVerificationError("no webhook signature matched", reason="no_matching_signature")


def verify_webhook(
    body: bytes | str,
    headers: Mapping[str, str],
    secrets: str | Iterable[str],
    *,
    tolerance_seconds: int = contract.WEBHOOK_TOLERANCE_SECONDS,
    now: float | None = None,
) -> Event:
    """Verify the signature, then parse the body: an envelope v1 whose ``eventId`` is the ``webhook-id``."""
    msg_id = verify_signature(body, headers, secrets, tolerance_seconds=tolerance_seconds, now=now)
    try:
        decoded: Any = json.loads(body)
    except ValueError:
        raise WebhookVerificationError("webhook body is not JSON", reason="invalid_payload") from None
    try:
        event = parse_event(decoded)
    except EventParseError as exc:
        raise WebhookVerificationError(
            f"webhook body is not an event envelope: {exc.message}", reason="invalid_payload"
        ) from None
    if event.event_id != msg_id:
        raise WebhookVerificationError(
            "the envelope eventId differs from webhook-id", reason="invalid_payload"
        )
    return event


#: The HTTP status to answer per outcome — the SAME in every official SDK, pinned by
#: the shared webhook test vectors (``responses``). Your own unusable secret is a configuration
#: fault on the receiver: 500, so that EVVA retries until it is fixed.
WEBHOOK_RESPONSE_STATUS: Final[Mapping[str, int]] = MappingProxyType(
    {
        "handled": 204,
        "duplicate": 204,
        "missing_headers": 401,
        "invalid_timestamp": 401,
        "timestamp_too_old": 401,
        "timestamp_too_new": 401,
        "no_matching_signature": 401,
        "invalid_payload": 400,
        "invalid_secret": 500,
        "handler_failed": 500,
    }
)


@dataclass(frozen=True)
class WebhookResult:
    """What became of one delivery. Answer it with ``status`` (no body is needed)."""

    status: int
    #: ``handled``, ``duplicate``, ``handler_failed`` or a verification reason.
    outcome: str
    #: The dedup key (``webhook-id`` = ``eventId``) once the delivery verified, else ``None``.
    event_id: str | None
    event: Event | None
    #: The verification error or the handler's exception.
    error: BaseException | None = None
    #: The dedup record could not be written after the handler succeeded: the event may be handled again.
    dedup_error: BaseException | None = None


def _result(
    outcome: str,
    event: Event | None,
    *,
    error: BaseException | None = None,
    dedup_error: BaseException | None = None,
) -> WebhookResult:
    return WebhookResult(
        status=WEBHOOK_RESPONSE_STATUS[outcome],
        outcome=outcome,
        event_id=None if event is None else event.event_id,
        event=event,
        error=error,
        dedup_error=dedup_error,
    )


class _WebhookBase:
    def __init__(
        self,
        secrets: str | Iterable[str],
        *,
        dedup_ttl_seconds: float,
        tolerance_seconds: int,
        clock: Callable[[], float] | None,
    ) -> None:
        self._secrets = (secrets,) if isinstance(secrets, str) else tuple(secrets)
        self._ttl = dedup_ttl_seconds
        self._tolerance = tolerance_seconds
        self._clock = clock

    def _verify(self, body: bytes | str, headers: Mapping[str, str]) -> Event | WebhookResult:
        try:
            return verify_webhook(
                body,
                headers,
                self._secrets,
                tolerance_seconds=self._tolerance,
                now=None if self._clock is None else self._clock(),
            )
        except WebhookVerificationError as exc:
            return _result(exc.reason, None, error=exc)


class WebhookHandler(_WebhookBase):
    """Verify, parse, deduplicate on ``event_id``, run ``on_event``; :meth:`handle` returns the status.

    ``dedup`` is the feed consumer's :class:`~evva_partner.events.stores.DedupStore` (default: an in-memory
    store — NOT durable, per handler instance; share a durable one between processes and with your feed
    consumer). The record is written AFTER ``on_event`` returned; two deliveries of one event reaching this
    handler at once run one after the other (the second is then a duplicate). An unreadable store means "maybe
    new" (handled, never skipped); a record that cannot be written leaves the delivery handled with
    ``dedup_error`` set. Keep ``on_event`` short (enqueue into your own durable queue): the answer waits for
    it, and raising answers 500 so EVVA retries.
    """

    def __init__(
        self,
        secrets: str | Iterable[str],
        on_event: Callable[[Event], object],
        *,
        dedup: DedupStore | None = None,
        dedup_ttl_seconds: float = DEFAULT_DEDUP_TTL_SECONDS,
        tolerance_seconds: int = contract.WEBHOOK_TOLERANCE_SECONDS,
        clock: Callable[[], float] | None = None,
    ) -> None:
        super().__init__(
            secrets, dedup_ttl_seconds=dedup_ttl_seconds, tolerance_seconds=tolerance_seconds, clock=clock
        )
        self._on_event = on_event
        self._dedup: DedupStore = InMemoryDedupStore() if dedup is None else dedup
        self._guard = threading.Lock()
        self._locks: dict[str, tuple[threading.Lock, list[int]]] = {}

    def handle(self, body: bytes | str, headers: Mapping[str, str]) -> WebhookResult:
        verified = self._verify(body, headers)
        if isinstance(verified, WebhookResult):
            return verified
        with self._exclusive(verified.event_id):
            return self._deliver(verified)

    def _deliver(self, event: Event) -> WebhookResult:
        try:
            seen = self._dedup.seen(event.event_id)
        except Exception:
            seen = False  # at-least-once: an unreadable store means "maybe new", never "skip"
        if seen:
            return _result("duplicate", event)
        try:
            self._on_event(event)
        except Exception as exc:
            return _result("handler_failed", event, error=exc)
        try:
            self._dedup.remember(event.event_id, self._ttl)
        except Exception as exc:
            return _result("handled", event, dedup_error=exc)
        return _result("handled", event)

    @contextmanager
    def _exclusive(self, key: str) -> Iterator[None]:
        with self._guard:
            lock, users = self._locks.setdefault(key, (threading.Lock(), [0]))
            users[0] += 1
        try:
            with lock:
                yield
        finally:
            with self._guard:
                users[0] -= 1
                if users[0] == 0:
                    del self._locks[key]


class AsyncWebhookHandler(_WebhookBase):
    """The asyncio twin of :class:`WebhookHandler`: ``on_event`` and the dedup store may be sync or async."""

    def __init__(
        self,
        secrets: str | Iterable[str],
        on_event: Callable[[Event], Awaitable[object] | object],
        *,
        dedup: AnyDedupStore | None = None,
        dedup_ttl_seconds: float = DEFAULT_DEDUP_TTL_SECONDS,
        tolerance_seconds: int = contract.WEBHOOK_TOLERANCE_SECONDS,
        clock: Callable[[], float] | None = None,
    ) -> None:
        super().__init__(
            secrets, dedup_ttl_seconds=dedup_ttl_seconds, tolerance_seconds=tolerance_seconds, clock=clock
        )
        self._on_event = on_event
        self._dedup: AnyDedupStore = InMemoryDedupStore() if dedup is None else dedup
        self._locks: dict[str, tuple[asyncio.Lock, list[int]]] = {}

    async def handle(self, body: bytes | str, headers: Mapping[str, str]) -> WebhookResult:
        verified = self._verify(body, headers)
        if isinstance(verified, WebhookResult):
            return verified
        async with self._exclusive(verified.event_id):
            return await self._deliver(verified)

    async def _deliver(self, event: Event) -> WebhookResult:
        try:
            seen = await _maybe_await(self._dedup.seen(event.event_id))
        except Exception:
            seen = False  # at-least-once: an unreadable store means "maybe new", never "skip"
        if seen:
            return _result("duplicate", event)
        try:
            await _maybe_await(self._on_event(event))
        except Exception as exc:
            return _result("handler_failed", event, error=exc)
        try:
            await _maybe_await(self._dedup.remember(event.event_id, self._ttl))
        except Exception as exc:
            return _result("handled", event, dedup_error=exc)
        return _result("handled", event)

    @asynccontextmanager
    async def _exclusive(self, key: str) -> AsyncIterator[None]:
        lock, users = self._locks.setdefault(key, (asyncio.Lock(), [0]))
        users[0] += 1
        try:
            async with lock:
                yield
        finally:
            users[0] -= 1
            if users[0] == 0:
                del self._locks[key]


async def _maybe_await(value: Any) -> Any:
    if inspect.isawaitable(value):
        return await value
    return value
