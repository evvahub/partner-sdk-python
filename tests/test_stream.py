from __future__ import annotations

import asyncio
from collections import Counter
from collections.abc import AsyncIterator, Callable

import pytest

from conftest import CLIENT_ID, CLIENT_SECRET
from evva_partner import (
    AsyncEvvaPartnerClient,
    ClientSecretBasic,
    Event,
    InMemoryCheckpointStore,
    InMemoryDedupStore,
    PartnerEventStream,
    RealtimeError,
    RetryPolicy,
)
from evva_partner.contract import APP_ME_PATH, EVENTS_PATH
from mock_http import MockServer, Recorded, Resp
from mock_ws import Conn, MockRealtimeServer
from test_feed import envelope

CH = "partner:application:cm0appl1cat10n00000000001"


class LiveFeed:
    def __init__(self) -> None:
        self.events: list[dict[str, object]] = []

    def __call__(self, req: Recorded) -> Resp:
        after = req.query.get("after")
        start = 0 if after is None else int(str(after)[1:])
        chunk = self.events[start:]
        return Resp(
            200, {"items": chunk, "nextCursor": chunk[-1]["cursor"] if chunk else after, "hasMore": False}
        )


@pytest.fixture
async def stream_client(
    server: MockServer, rt_server: MockRealtimeServer
) -> AsyncIterator[AsyncEvvaPartnerClient]:
    async with AsyncEvvaPartnerClient(
        base_url=server.url,
        auth=ClientSecretBasic(CLIENT_ID, CLIENT_SECRET),
        realtime_url=rt_server.url,
        retry=RetryPolicy(max_attempts=2, base_delay=0.0, max_delay=0.0),
    ) as c:
        yield c


async def wait_until(predicate: Callable[[], bool], timeout: float = 5.0) -> None:
    async def poll() -> None:
        while not predicate():  # noqa: ASYNC110 - polling an arbitrary predicate
            await asyncio.sleep(0.01)

    await asyncio.wait_for(poll(), timeout)


async def test_realtime_and_feed_deliver_each_event_once_and_only_the_feed_checkpoints(
    server: MockServer, rt_server: MockRealtimeServer, stream_client: AsyncEvvaPartnerClient
) -> None:
    feed = LiveFeed()
    feed.events = [envelope(1), envelope(2)]
    server.on("GET", EVENTS_PATH, feed)
    server.on("GET", APP_ME_PATH, Resp(200, {"application": {"id": "cm0appl1cat10n00000000001"}}))
    realtime_sent = asyncio.Event()

    async def script(conn: Conn) -> None:
        await conn.send_event(CH, 1, envelope(3))  # realtime is ahead of the feed
        await conn.wait_ack(CH, 1)
        feed.events.append(envelope(3))  # ...the feed records it too
        realtime_sent.set()
        await conn.send_error("RESUME_REJECTED", f"channel '{CH}' resume gap", channel=CH)

    rt_server.scripts = [script]
    checkpoints = InMemoryCheckpointStore()
    handled: list[str] = []

    async def handler(event: Event) -> None:
        handled.append(event.event_id)

    stream = PartnerEventStream(
        stream_client,
        consumer_id="crm",
        handler=handler,
        checkpoints=checkpoints,
        dedup=InMemoryDedupStore(),
        feed_poll_interval=60.0,
    )
    task = asyncio.ensure_future(stream.run())
    await asyncio.wait_for(realtime_sent.wait(), 5)
    await wait_until(lambda: checkpoints.load("crm") == "c3")
    stream.stop()
    await asyncio.wait_for(task, 5)

    assert Counter(handled) == Counter({"evt_1": 1, "evt_2": 1, "evt_3": 1})
    assert stream.handled_realtime == 1
    assert stream.handled_feed == 2
    (conn,) = rt_server.connections
    assert conn.subscribed == [CH]  # the channel came from app.me()


async def test_realtime_failure_falls_back_to_the_feed(
    server: MockServer, rt_server: MockRealtimeServer, stream_client: AsyncEvvaPartnerClient
) -> None:
    feed = LiveFeed()
    server.on("GET", EVENTS_PATH, feed)
    rt_server.accept_credential = lambda credential: False
    handled: list[str] = []
    stream = PartnerEventStream(
        stream_client,
        consumer_id="crm",
        handler=lambda e: handled.append(e.event_id),
        checkpoints=InMemoryCheckpointStore(),
        dedup=InMemoryDedupStore(),
        application_id="cm0appl1cat10n00000000001",
        feed_poll_interval=60.0,
        fallback_poll_interval=0.05,
        realtime_options={"max_auth_failures": 0},
    )
    task = asyncio.ensure_future(stream.run())
    await wait_until(lambda: stream.realtime_failure is not None)
    assert isinstance(stream.realtime_failure, RealtimeError)
    feed.events.append(envelope(1))
    await wait_until(lambda: handled == ["evt_1"])
    stream.stop()
    await asyncio.wait_for(task, 5)


async def test_a_realtime_handler_failure_is_retried_by_the_feed(
    server: MockServer, rt_server: MockRealtimeServer, stream_client: AsyncEvvaPartnerClient
) -> None:
    feed = LiveFeed()
    server.on("GET", EVENTS_PATH, feed)

    async def script(conn: Conn) -> None:
        await conn.send_event(CH, 1, envelope(1))
        await conn.wait_ack(CH, 1)
        feed.events.append(envelope(1))  # the record, which the feed redelivers after the hint below
        await conn.send_error("RESUME_REJECTED", f"channel '{CH}' resume gap", channel=CH)

    rt_server.scripts = [script]
    attempts: list[str] = []

    def handler(event: Event) -> None:
        attempts.append(event.event_id)
        if len(attempts) == 1:
            raise RuntimeError("first try fails")

    checkpoints = InMemoryCheckpointStore()
    stream = PartnerEventStream(
        stream_client,
        consumer_id="crm",
        handler=handler,
        checkpoints=checkpoints,
        dedup=InMemoryDedupStore(),
        application_id="cm0appl1cat10n00000000001",
        feed_poll_interval=60.0,
    )
    task = asyncio.ensure_future(stream.run())
    await wait_until(lambda: checkpoints.load("crm") == "c1")
    stream.stop()
    await asyncio.wait_for(task, 5)
    assert attempts == ["evt_1", "evt_1"]
    assert rt_server.connections[0].acks == [(CH, 1)]  # realtime moved on; the feed owned the retry
