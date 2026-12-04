from __future__ import annotations

import asyncio
import threading
from pathlib import Path
from typing import Any

import pytest

from evva_partner import (
    AsyncEvvaPartnerClient,
    CursorExpiredError,
    Event,
    EvvaPartnerClient,
    FeedConsumer,
    InMemoryCheckpointStore,
    InMemoryDedupStore,
    SQLiteStore,
)
from evva_partner.contract import EVENTS_PATH
from evva_partner.events import AsyncFeedConsumer
from mock_http import MockServer, Recorded, Resp


def envelope(n: int, *, event_id: str | None = None) -> dict[str, Any]:
    return {
        "eventId": event_id or f"evt_{n}",
        "type": "message.received",
        "schemaVersion": 1,
        "occurredAt": "2026-12-01T10:00:00.000Z",
        "publishedAt": "2026-12-01T10:00:00.050Z",
        "applicationId": "app_1",
        "agencyId": "ag_1",
        "creatorId": "cr_1",
        "conversationId": "cv_1",
        "correlationId": None,
        "cursor": f"c{n}",
        "data": {"messageId": f"m{n}"},
        "futureField": {"kept": True},
    }


class Feed:
    """A feed with `total` events, served `page` at a time after the requested cursor."""

    def __init__(self, total: int, page: int = 2) -> None:
        self.events = [envelope(n) for n in range(1, total + 1)]
        self.page = page
        self.expired: set[str] = set()

    def __call__(self, req: Recorded) -> Resp:
        after = req.query.get("after")
        if after in self.expired:
            return Resp(410, {"code": "CURSOR_EXPIRED", "error": "cursor older than retention"})
        start = 0 if after is None else int(after[1:])
        limit = int(req.query.get("limit", self.page))
        chunk = self.events[start : start + min(limit, self.page)]
        more = start + len(chunk) < len(self.events)
        return Resp(
            200, {"items": chunk, "nextCursor": chunk[-1]["cursor"] if chunk else after, "hasMore": more}
        )


def test_consumes_every_event_and_checkpoints_after_each(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on("GET", EVENTS_PATH, Feed(5))
    store = InMemoryCheckpointStore()
    seen: list[tuple[str, str | None]] = []

    def handler(event: Event) -> None:
        # The checkpoint visible while the handler runs is the PREVIOUS event's.
        seen.append((event.event_id, store.load("crm")))

    consumer = FeedConsumer(client, consumer_id="crm", handler=handler, checkpoints=store)
    consumer.run(stop_when_idle=True)
    assert seen == [("evt_1", None), ("evt_2", "c1"), ("evt_3", "c2"), ("evt_4", "c3"), ("evt_5", "c4")]
    assert store.load("crm") == "c5"
    assert consumer.handled == 5


def test_event_envelope_is_typed_and_keeps_unknown_fields(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on("GET", EVENTS_PATH, Feed(1))
    got: list[Event] = []
    FeedConsumer(client, consumer_id="x", handler=got.append, checkpoints=InMemoryCheckpointStore()).run(
        stop_when_idle=True
    )
    (event,) = got
    assert event.type == "message.received"
    assert event.is_known_type
    assert (event.creator_id, event.conversation_id) == ("cr_1", "cv_1")
    assert not hasattr(event, "sequence")  # no global sequence in the envelope; eventId is the identity
    assert event.data == {"messageId": "m1"}
    assert event.raw["futureField"] == {"kept": True}


def test_handler_failure_keeps_the_checkpoint_and_redelivers_on_restart(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on("GET", EVENTS_PATH, Feed(4))
    store = InMemoryCheckpointStore()
    calls: list[str] = []

    def flaky(event: Event) -> None:
        calls.append(event.event_id)
        if event.event_id == "evt_3" and calls.count("evt_3") == 1:
            raise RuntimeError("downstream unavailable")

    consumer = FeedConsumer(client, consumer_id="crm", handler=flaky, checkpoints=store)
    with pytest.raises(RuntimeError):
        consumer.run(stop_when_idle=True)
    assert store.load("crm") == "c2"  # never past the failed event

    FeedConsumer(client, consumer_id="crm", handler=flaky, checkpoints=store).run(stop_when_idle=True)
    assert calls == ["evt_1", "evt_2", "evt_3", "evt_3", "evt_4"]
    assert store.load("crm") == "c4"


def test_dedup_skips_repeats_and_remembers_only_after_success(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    feed = Feed(3)
    feed.events.insert(2, envelope(2, event_id="evt_2"))  # a redelivered duplicate
    feed.events[2]["cursor"] = "c3"
    feed.events[3]["cursor"] = "c4"
    feed.events.append({**envelope(5), "cursor": "c5"})
    server.on("GET", EVENTS_PATH, feed)
    dedup = InMemoryDedupStore()
    handled: list[str] = []
    consumer = FeedConsumer(
        client,
        consumer_id="d",
        handler=lambda e: handled.append(e.event_id),
        checkpoints=InMemoryCheckpointStore(),
        dedup=dedup,
    )
    consumer.run(stop_when_idle=True)
    assert handled == ["evt_1", "evt_2", "evt_3", "evt_5"]
    assert consumer.skipped_duplicates == 1

    failing = InMemoryDedupStore()

    def boom(event: Event) -> None:
        raise RuntimeError("x")

    with pytest.raises(RuntimeError):
        FeedConsumer(
            client, consumer_id="f", handler=boom, checkpoints=InMemoryCheckpointStore(), dedup=failing
        ).run(stop_when_idle=True)
    assert not failing.seen("evt_1")


def test_cursor_expired_calls_the_resync_callback(server: MockServer, client: EvvaPartnerClient) -> None:
    feed = Feed(4)
    feed.expired.add("c1")
    server.on("GET", EVENTS_PATH, feed)
    store = InMemoryCheckpointStore()
    store.save("crm", "c1")
    resyncs: list[tuple[str | None, str | None]] = []

    def on_expired(error: CursorExpiredError, cursor: str | None) -> str | None:
        resyncs.append((error.code, cursor))
        return "c2"  # e.g. after re-reading conversations over REST, continue from a fresh position

    handled: list[str] = []
    FeedConsumer(
        client,
        consumer_id="crm",
        handler=lambda e: handled.append(e.event_id),
        checkpoints=store,
        on_cursor_expired=on_expired,
    ).run(stop_when_idle=True)
    assert resyncs == [("CURSOR_EXPIRED", "c1")]
    assert handled == ["evt_3", "evt_4"]


def test_cursor_expired_without_a_callback_raises(server: MockServer, client: EvvaPartnerClient) -> None:
    feed = Feed(2)
    feed.expired.add("c1")
    server.on("GET", EVENTS_PATH, feed)
    store = InMemoryCheckpointStore()
    store.save("crm", "c1")
    with pytest.raises(CursorExpiredError):
        FeedConsumer(client, consumer_id="crm", handler=lambda e: None, checkpoints=store).run()


def test_stop_finishes_the_in_flight_handler_and_saves(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("GET", EVENTS_PATH, Feed(10, page=10))
    store = InMemoryCheckpointStore()
    entered = threading.Event()
    release = threading.Event()
    done: list[str] = []
    consumer: FeedConsumer

    def slow(event: Event) -> None:
        if event.event_id == "evt_3":
            entered.set()
            release.wait(5)
        done.append(event.event_id)

    consumer = FeedConsumer(client, consumer_id="crm", handler=slow, checkpoints=store)
    thread = threading.Thread(target=consumer.run)
    thread.start()
    assert entered.wait(5)
    consumer.stop()
    release.set()
    thread.join(5)
    assert not thread.is_alive()
    assert done == ["evt_1", "evt_2", "evt_3"]  # the in-flight one finished; nothing new started
    assert store.load("crm") == "c3"


def test_transient_errors_back_off_and_continue(server: MockServer, client: EvvaPartnerClient) -> None:
    feed = Feed(1)
    responses = iter([Resp(503, {"code": "UNAVAILABLE", "error": "x"}, headers={"Retry-After": "0"})] * 3)

    def flaky(req: Recorded) -> Resp:
        return next(responses, None) or feed(req)

    server.on("GET", EVENTS_PATH, flaky)
    handled: list[str] = []
    FeedConsumer(
        client,
        consumer_id="t",
        handler=lambda e: handled.append(e.event_id),
        checkpoints=InMemoryCheckpointStore(),
    ).run(stop_when_idle=True)
    assert handled == ["evt_1"]


def test_sqlite_store_is_durable_across_reopen(tmp_path: Path) -> None:
    path = tmp_path / "state.db"
    now = [1000.0]
    with SQLiteStore(path, namespace="crm", clock=lambda: now[0]) as store:
        assert store.load("crm") is None
        store.save("crm", "c41")
        store.save("crm", "c42")
        store.remember("evt_1", ttl_seconds=60)
    with SQLiteStore(path, namespace="crm", clock=lambda: now[0]) as reopened:
        assert reopened.load("crm") == "c42"
        assert reopened.seen("evt_1")
        now[0] += 61
        assert not reopened.seen("evt_1")
    with SQLiteStore(path, namespace="other", clock=lambda: 1000.0) as other:
        assert not other.seen("evt_1")  # dedup sets are per namespace
        assert other.load("crm") == "c42"


def test_sqlite_store_survives_a_consumer_restart(
    server: MockServer, client: EvvaPartnerClient, tmp_path: Path
) -> None:
    server.on("GET", EVENTS_PATH, Feed(3))
    path = tmp_path / "feed.db"
    first: list[str] = []
    with SQLiteStore(path) as store:
        FeedConsumer(
            client,
            consumer_id="crm",
            handler=lambda e: first.append(e.event_id),
            checkpoints=store,
            dedup=store,
        ).run(stop_when_idle=True)
    server.on("GET", EVENTS_PATH, Feed(5))
    second: list[str] = []
    with SQLiteStore(path) as store:
        FeedConsumer(
            client,
            consumer_id="crm",
            handler=lambda e: second.append(e.event_id),
            checkpoints=store,
            dedup=store,
        ).run(stop_when_idle=True)
    assert first == ["evt_1", "evt_2", "evt_3"]
    assert second == ["evt_4", "evt_5"]


def test_in_memory_dedup_expires_and_is_bounded() -> None:
    now = [0.0]
    dedup = InMemoryDedupStore(max_entries=2, clock=lambda: now[0])
    dedup.remember("a", 10)
    dedup.remember("b", 10)
    dedup.remember("c", 10)
    assert not dedup.seen("a")
    assert dedup.seen("b")
    assert dedup.seen("c")
    now[0] = 11
    assert not dedup.seen("b")


class AsyncStore:
    """An async checkpoint store (the async consumer accepts either kind)."""

    def __init__(self) -> None:
        self.cursors: dict[str, str] = {}

    async def load(self, consumer_id: str) -> str | None:
        return self.cursors.get(consumer_id)

    async def save(self, consumer_id: str, cursor: str) -> None:
        self.cursors[consumer_id] = cursor


async def test_async_consumer_with_async_store_and_async_handler(
    server: MockServer, aclient: AsyncEvvaPartnerClient
) -> None:
    server.on("GET", EVENTS_PATH, Feed(3))
    store = AsyncStore()
    handled: list[str] = []

    async def handler(event: Event) -> None:
        await asyncio.sleep(0)
        handled.append(event.event_id)

    consumer = AsyncFeedConsumer(
        aclient, consumer_id="a", handler=handler, checkpoints=store, dedup=InMemoryDedupStore()
    )
    await consumer.run(stop_when_idle=True)
    assert handled == ["evt_1", "evt_2", "evt_3"]
    assert store.cursors == {"a": "c3"}


async def test_async_cancellation_is_graceful(server: MockServer, aclient: AsyncEvvaPartnerClient) -> None:
    server.on("GET", EVENTS_PATH, Feed(5, page=5))
    store = InMemoryCheckpointStore()
    entered = asyncio.Event()
    finished: list[str] = []

    async def handler(event: Event) -> None:
        if event.event_id == "evt_2":
            entered.set()
            await asyncio.sleep(0.2)
        finished.append(event.event_id)

    consumer = AsyncFeedConsumer(aclient, consumer_id="g", handler=handler, checkpoints=store)
    task = asyncio.ensure_future(consumer.run())
    await entered.wait()
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert finished == ["evt_1", "evt_2"]  # the in-flight handler completed despite the cancel
    assert store.load("g") == "c2"


async def test_async_stop_and_wake(server: MockServer, aclient: AsyncEvvaPartnerClient) -> None:
    feed = Feed(0)
    server.on("GET", EVENTS_PATH, feed)
    handled: list[str] = []
    consumer = AsyncFeedConsumer(
        aclient,
        consumer_id="w",
        handler=lambda e: handled.append(e.event_id),
        checkpoints=InMemoryCheckpointStore(),
        poll_interval=60.0,
    )
    task = asyncio.ensure_future(consumer.run())
    await asyncio.sleep(0.1)
    feed.events.append(envelope(1))
    consumer.wake()  # no 60 s wait: a realtime hint (or a resync) polls now
    for _ in range(50):
        if handled:
            break
        await asyncio.sleep(0.05)
    consumer.stop()
    await asyncio.wait_for(task, 5)
    assert handled == ["evt_1"]
