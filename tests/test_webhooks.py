from __future__ import annotations

import asyncio
import base64
import json
import threading
import time
from typing import Any

import pytest

from evva_partner import (
    AsyncWebhookHandler,
    InMemoryDedupStore,
    WebhookHandler,
    WebhookVerificationError,
    verify_signature,
    verify_webhook,
)
from evva_partner.events.model import Event
from evva_partner.webhooks import decode_secret, sign

SECRET = "whsec_" + base64.b64encode(b"synthetic-test-secret-32-bytes!!").decode()
OLD_SECRET = "whsec_" + base64.b64encode(b"previous-synthetic-secret-bytes!").decode()
NOW = 1_764_583_200  # 2025-12-01T10:00:00Z
EVENT = {
    "eventId": "evt_1",
    "type": "ppv.purchased",
    "schemaVersion": 1,
    "occurredAt": "2026-12-01T10:00:00.000Z",
    "creatorId": "cr_1",
    "conversationId": "cv_1",
    "cursor": "c1",
    "data": {"messageId": "m1"},
}
BODY = json.dumps(EVENT).encode()


def headers(signature: str, *, msg_id: str = "msg_1", ts: int = NOW) -> dict[str, str]:
    return {"webhook-id": msg_id, "webhook-timestamp": str(ts), "webhook-signature": signature}


def test_valid_webhook_parses_the_event_envelope() -> None:
    signed = headers(sign(SECRET, "evt_1", NOW, BODY), msg_id="evt_1")
    event = verify_webhook(BODY, signed, SECRET, now=NOW)
    assert (event.event_id, event.type, event.creator_id) == ("evt_1", "ppv.purchased", "cr_1")
    assert event.data == {"messageId": "m1"}


def test_headers_are_case_insensitive() -> None:
    raw = headers(sign(SECRET, "msg_1", NOW, BODY))
    shouted = {k.upper(): v for k, v in raw.items()}
    assert verify_signature(BODY, shouted, SECRET, now=NOW) == "msg_1"


@pytest.mark.parametrize(
    ("body", "hdrs"),
    [
        (BODY + b" ", None),  # body tampered
        (BODY.replace(b"cr_1", b"cr_2"), None),
        (BODY, {"webhook-id": "msg_2"}),  # id tampered
        (BODY, {"webhook-timestamp": str(NOW + 1)}),  # timestamp tampered
    ],
)
def test_tampering_is_detected(body: bytes, hdrs: dict[str, str] | None) -> None:
    signed = headers(sign(SECRET, "msg_1", NOW, BODY))
    signed.update(hdrs or {})
    with pytest.raises(WebhookVerificationError, match="no webhook signature matched"):
        verify_signature(body, signed, SECRET, now=NOW)


def test_signature_tampering_and_wrong_secret() -> None:
    good = sign(SECRET, "msg_1", NOW, BODY)
    flipped = good[:-5] + ("A" if good[-5] != "A" else "B") + good[-4:]
    for signature in (flipped, "v1,", "v1,not-base64!!", "v2," + good[3:], good[3:]):
        with pytest.raises(WebhookVerificationError):
            verify_signature(BODY, headers(signature), SECRET, now=NOW)
    with pytest.raises(WebhookVerificationError):
        verify_signature(BODY, headers(good), OLD_SECRET, now=NOW)


def test_expired_and_future_timestamps_are_refused() -> None:
    old_ts = NOW - 301
    with pytest.raises(WebhookVerificationError, match="too old"):
        verify_signature(BODY, headers(sign(SECRET, "msg_1", old_ts, BODY), ts=old_ts), SECRET, now=NOW)
    future_ts = NOW + 301
    with pytest.raises(WebhookVerificationError, match="future"):
        verify_signature(BODY, headers(sign(SECRET, "msg_1", future_ts, BODY), ts=future_ts), SECRET, now=NOW)
    edge = NOW - 300
    assert verify_signature(BODY, headers(sign(SECRET, "msg_1", edge, BODY), ts=edge), SECRET, now=NOW)
    with pytest.raises(WebhookVerificationError, match="integer"):
        verify_signature(BODY, {**headers("v1,x"), "webhook-timestamp": "yesterday"}, SECRET, now=NOW)


def test_rotation_multiple_signatures_and_multiple_secrets() -> None:
    by_old = sign(OLD_SECRET, "msg_1", NOW, BODY)
    by_new = sign(SECRET, "msg_1", NOW, BODY)
    both = f"v1a,ignored-future-scheme {by_old} {by_new}"
    # Receiver already switched to the new secret only:
    assert verify_signature(BODY, headers(both), [SECRET], now=NOW) == "msg_1"
    # Receiver still on the old secret only:
    assert verify_signature(BODY, headers(both), OLD_SECRET, now=NOW) == "msg_1"
    # Sender signs with the new secret only; receiver accepts old OR new during the overlap:
    assert verify_signature(BODY, headers(by_new), [OLD_SECRET, SECRET], now=NOW) == "msg_1"


def test_missing_headers_and_bad_configuration() -> None:
    signed = headers(sign(SECRET, "msg_1", NOW, BODY))
    for name in ("webhook-id", "webhook-timestamp", "webhook-signature"):
        partial = {k: v for k, v in signed.items() if k != name}
        with pytest.raises(WebhookVerificationError, match=name):
            verify_signature(BODY, partial, SECRET, now=NOW)
    with pytest.raises(WebhookVerificationError, match="no webhook secret"):
        verify_signature(BODY, signed, [], now=NOW)
    with pytest.raises(WebhookVerificationError, match="base64"):
        decode_secret("whsec_***not base64***")


def test_errors_never_echo_secrets_or_signatures() -> None:
    good = sign(SECRET, "msg_1", NOW, BODY)
    with pytest.raises(WebhookVerificationError) as info:
        verify_signature(BODY + b"x", headers(good), SECRET, now=NOW)
    assert SECRET not in str(info.value)
    assert good not in str(info.value)


def test_verified_body_must_be_an_event_envelope() -> None:
    body = b'{"hello": "world"}'
    with pytest.raises(WebhookVerificationError, match="event envelope"):
        verify_webhook(body, headers(sign(SECRET, "msg_1", NOW, body)), SECRET, now=NOW)
    body = b"not json"
    with pytest.raises(WebhookVerificationError, match="JSON"):
        verify_webhook(body, headers(sign(SECRET, "msg_1", NOW, body)), SECRET, now=NOW)


# ── WebhookHandler: eventId dedup with the feed consumer's DedupStore ──────────────────────────────────────


def delivery(n: int, *, msg_id: str | None = None, **fields: Any) -> tuple[bytes, dict[str, str]]:
    event = {**EVENT, "eventId": f"evt_{n:04d}", **fields}
    body = json.dumps(event).encode()
    mid = msg_id or str(event["eventId"])
    return body, headers(sign(SECRET, mid, NOW, body), msg_id=mid)


def receiver(**options: Any) -> tuple[WebhookHandler, list[str]]:
    handled: list[str] = []
    on_event = options.pop("on_event", None)

    def record(event: Event) -> None:
        handled.append(event.event_id)
        if on_event is not None:
            on_event(event)

    return WebhookHandler(SECRET, record, clock=lambda: NOW, **options), handled


def test_a_repeated_delivery_is_a_duplicate_and_the_handler_ran_once() -> None:
    handler, handled = receiver()
    body, hdrs = delivery(1)
    first, second = handler.handle(body, hdrs), handler.handle(body, hdrs)
    assert (first.outcome, first.status, first.event_id) == ("handled", 204, "evt_0001")
    assert (second.outcome, second.status, second.event_id) == ("duplicate", 204, "evt_0001")
    assert handled == ["evt_0001"]


def test_a_failing_handler_answers_500_records_nothing_and_the_retry_is_handled() -> None:
    failing = [True]

    def maybe_fail(_event: Event) -> None:
        if failing[0]:
            raise RuntimeError("downstream busy")

    handler, handled = receiver(on_event=maybe_fail)
    body, hdrs = delivery(2)
    first = handler.handle(body, hdrs)
    assert (first.outcome, first.status) == ("handler_failed", 500)
    assert isinstance(first.error, RuntimeError)
    failing[0] = False
    assert handler.handle(body, hdrs).outcome == "handled"
    assert handler.handle(body, hdrs).outcome == "duplicate"
    assert handled == ["evt_0002", "evt_0002"]


def test_one_dedup_store_for_the_feed_and_the_webhooks() -> None:
    shared = InMemoryDedupStore()
    shared.remember("evt_0003", 60)  # what FeedConsumer records after its handler succeeded
    handler, handled = receiver(dedup=shared)
    assert handler.handle(*delivery(3)).outcome == "duplicate"
    assert handler.handle(*delivery(4)).outcome == "handled"
    assert shared.seen("evt_0004")
    assert handled == ["evt_0004"]


def test_two_deliveries_of_one_event_at_once_run_one_after_the_other() -> None:
    gate, entered = threading.Event(), threading.Event()

    def slow(_event: Event) -> None:
        entered.set()
        assert gate.wait(5)

    handler, handled = receiver(on_event=slow)
    body, hdrs = delivery(5)
    results: list[str] = []
    threads = [
        threading.Thread(target=lambda: results.append(handler.handle(body, hdrs).outcome)) for _ in range(2)
    ]
    for thread in threads:
        thread.start()
    assert entered.wait(5)
    time.sleep(0.05)  # the second delivery reaches the handler while the first is still inside on_event
    gate.set()
    for thread in threads:
        thread.join(5)
    assert sorted(results) == ["duplicate", "handled"]
    assert handled == ["evt_0005"]


def test_events_of_different_creators_on_one_endpoint_are_never_merged() -> None:
    seen: list[tuple[str, str | None]] = []
    handler, _ = receiver(on_event=lambda event: seen.append((event.event_id, event.creator_id)))
    handler.handle(*delivery(6, creatorId="creator_a"))
    handler.handle(*delivery(7, creatorId="creator_b"))
    handler.handle(*delivery(8, creatorId="creator_a"))
    assert seen == [("evt_0006", "creator_a"), ("evt_0007", "creator_b"), ("evt_0008", "creator_a")]


class BrokenStore:
    def seen(self, event_id: str) -> bool:
        raise OSError("store down")

    def remember(self, event_id: str, ttl_seconds: float) -> None:
        raise OSError("store down")


def test_an_unreadable_store_means_maybe_new_and_an_unwritable_one_is_reported() -> None:
    handler, handled = receiver(dedup=BrokenStore())
    result = handler.handle(*delivery(9))
    assert (result.outcome, result.status) == ("handled", 204)
    assert isinstance(result.dedup_error, OSError)
    assert handled == ["evt_0009"]


def test_a_body_whose_event_id_is_not_the_webhook_id_is_refused() -> None:
    handler, handled = receiver()
    result = handler.handle(*delivery(10, msg_id="evt_other"))
    assert (result.outcome, result.status, result.event_id) == ("invalid_payload", 400, None)
    assert handled == []


async def test_the_async_handler_dedups_with_an_async_store_and_an_async_handler() -> None:
    class AsyncStore:
        def __init__(self) -> None:
            self.ids: set[str] = set()

        async def seen(self, event_id: str) -> bool:
            return event_id in self.ids

        async def remember(self, event_id: str, ttl_seconds: float) -> None:
            self.ids.add(event_id)

    gate = asyncio.Event()
    handled: list[str] = []

    async def on_event(event: Event) -> None:
        await gate.wait()
        handled.append(event.event_id)

    store = AsyncStore()
    handler = AsyncWebhookHandler(SECRET, on_event, dedup=store, clock=lambda: NOW)
    body, hdrs = delivery(11)
    both = asyncio.gather(handler.handle(body, hdrs), handler.handle(body, hdrs))
    await asyncio.sleep(0.01)
    gate.set()
    assert sorted(r.outcome for r in await both) == ["duplicate", "handled"]
    assert handled == ["evt_0011"]
    assert store.ids == {"evt_0011"}
    failing = AsyncWebhookHandler(SECRET, lambda _e: 1 / 0, clock=lambda: NOW)
    result = await failing.handle(*delivery(12))
    assert (result.outcome, result.status) == ("handler_failed", 500)
