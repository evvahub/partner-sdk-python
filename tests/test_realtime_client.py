from __future__ import annotations

import asyncio
import random
from collections.abc import Callable
from typing import Any

import pytest

from evva_partner import AuthError, ConfigurationError, RealtimeClient, RealtimeError, RealtimeEvent, Resync
from mock_ws import Conn, MockRealtimeServer

CH = "partner:application:cm0appl1cat10n00000000001"


class FakeTokens:
    def __init__(self, tokens: list[str] | None = None, expires_in: float = 900.0) -> None:
        self._queue = list(tokens or [f"evpa_test_{n}" for n in range(1, 50)])
        self._current: str | None = None
        self.issued: list[str] = []
        self.invalidated: list[str | None] = []
        self._expires_in = expires_in

    async def get_token(self) -> str:
        if self._current is None:
            self._current = self._queue.pop(0)
            self.issued.append(self._current)
        return self._current

    async def invalidate(self, token: str | None = None) -> None:
        self.invalidated.append(token)
        if token is None or token == self._current:
            self._current = None

    def expires_in(self) -> float | None:
        return self._expires_in


async def wait_until(predicate: Callable[[], bool], timeout: float = 5.0) -> None:
    async def poll() -> None:
        while not predicate():  # noqa: ASYNC110 - polling an arbitrary predicate
            await asyncio.sleep(0.01)

    await asyncio.wait_for(poll(), timeout)


def make_client(
    server: MockRealtimeServer,
    handler: Any,
    *,
    tokens: FakeTokens | None = None,
    resyncs: list[Resync] | None = None,
    **options: Any,
) -> RealtimeClient:
    async def on_resync(resync: Resync) -> None:
        if resyncs is not None:
            resyncs.append(resync)

    options.setdefault("reconnect_base", 0.01)
    options.setdefault("reconnect_max", 0.02)
    return RealtimeClient(
        tokens=tokens or FakeTokens(),
        url=server.url,
        channels=[CH],
        handler=handler,
        on_resync=on_resync,
        user_agent="evva-partner-sdk-python/test",
        **options,
    )


async def stop(client: RealtimeClient, task: asyncio.Task[None]) -> None:
    client.stop()
    await asyncio.wait_for(task, 5)


async def test_handshake_subscribe_deliver_and_ack_after_the_handler(rt_server: MockRealtimeServer) -> None:
    gate = asyncio.Event()
    delivered: list[RealtimeEvent] = []

    async def script(conn: Conn) -> None:
        await conn.send_event(CH, 1, {"eventId": "evt_1", "type": "message.received", "cursor": "c1"})
        await conn.send_event(CH, 2, {"eventId": "evt_2", "type": "message.sent"})

    rt_server.scripts = [script]

    async def handler(event: RealtimeEvent) -> None:
        if event.seq == 1:
            await gate.wait()
        delivered.append(event)

    resyncs: list[Resync] = []
    client = make_client(rt_server, handler, resyncs=resyncs)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: bool(rt_server.connections) and bool(rt_server.connections[0].subscribed))
    conn = rt_server.connections[0]
    await asyncio.sleep(0.2)
    assert conn.acks == []  # the handler has not finished: nothing acknowledged yet
    gate.set()
    await conn.wait_ack(CH, 2)
    await stop(client, task)

    assert conn.path == "/realtime"
    assert "origin" not in conn.headers
    assert "cookie" not in conn.headers
    assert "authorization" not in conn.headers
    assert conn.headers["user-agent"] == "evva-partner-sdk-python/test"
    assert conn.hello is not None
    assert conn.hello["payload"] == {"credential": "evpa_test_1", "principal": "application"}
    subscribe = next(f for f in conn.frames if f["type"] == "subscribe")
    assert subscribe["payload"] == {"channels": [CH]}
    assert conn.acks == [(CH, 1), (CH, 2)]
    acks = [f for f in conn.frames if f["type"] == "ack"]
    assert all(a["payload"] == {} and a["channel"] == CH for a in acks)
    assert [e.seq for e in delivered] == [1, 2]
    first = delivered[0].event
    assert first is not None
    assert first.event_id == "evt_1"
    assert client.cursors == {CH: 2}
    assert [r.reason for r in resyncs] == ["NO_RESUME"]
    assert rt_server.violations == []


async def test_reconnect_resumes_with_the_previous_connection_ref_and_cursors(
    rt_server: MockRealtimeServer,
) -> None:
    async def first(conn: Conn) -> None:
        await conn.send_event(CH, 1, {"eventId": "evt_1", "type": "t"})
        await conn.send_event(CH, 2, {"eventId": "evt_2", "type": "t"})
        await conn.wait_ack(CH, 2)
        await conn.close(1001, "SERVER_SHUTDOWN")

    async def second(conn: Conn) -> None:
        # The server replays from ITS resume point, which may be below the client's (a lost ack): an overlap.
        await conn.send_event(CH, 2, {"eventId": "evt_2", "type": "t"})
        await conn.send_event(CH, 3, {"eventId": "evt_3", "type": "t"})

    rt_server.scripts = [first, second]
    seen: list[int | None] = []
    resyncs: list[Resync] = []
    client = make_client(rt_server, lambda e: seen.append(e.seq), resyncs=resyncs)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: len(rt_server.connections) == 2 and (CH, 3) in rt_server.connections[1].acks)
    await stop(client, task)

    old, new = rt_server.connections
    assert new.hello is not None
    assert new.hello["payload"]["resume"] == {
        "token": old.connection_ref,
        "cursors": [{"channel": CH, "seq": 2}],
        "supersede": True,
    }
    assert seen == [1, 2, 3]  # the replayed duplicate was not handed to the handler twice
    assert [r.reason for r in resyncs] == ["NO_RESUME"]  # the resume was accepted: no catch-up needed
    assert client.resume_token == new.connection_ref


async def test_refused_resume_drops_marks_and_requests_a_resync(rt_server: MockRealtimeServer) -> None:
    async def first(conn: Conn) -> None:
        await conn.send_event(CH, 5, {"eventId": "a", "type": "t"})
        await conn.wait_ack(CH, 5)
        await conn.close(1001)

    async def second(conn: Conn) -> None:
        await conn.send_event(CH, 2, {"eventId": "b", "type": "t"})  # the stream restarted meanwhile

    rt_server.scripts = [first, second]
    rt_server.resume_policy = lambda conn, req: (
        {"attempted": True, "ok": False, "reason": "unknown_token"}
        if req
        else {"attempted": False, "ok": False}
    )
    seen: list[int | None] = []
    resyncs: list[Resync] = []
    client = make_client(rt_server, lambda e: seen.append(e.seq), resyncs=resyncs)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: seen == [5, 2])
    await stop(client, task)
    assert [(r.reason, r.detail) for r in resyncs] == [("NO_RESUME", ""), ("RESUME_REFUSED", "unknown_token")]


async def test_resume_rejected_for_a_channel_triggers_a_resync(rt_server: MockRealtimeServer) -> None:
    async def script(conn: Conn) -> None:
        await conn.send_error(
            "RESUME_REJECTED", f"channel '{CH}' resume gap: refetch from the owning context", channel=CH
        )
        await conn.send_event(CH, 40, {"eventId": "x", "type": "t"})

    rt_server.scripts = [script]
    resyncs: list[Resync] = []
    seen: list[int | None] = []
    client = make_client(rt_server, lambda e: seen.append(e.seq), resyncs=resyncs)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: seen == [40])
    await stop(client, task)
    assert [(r.reason, r.channel) for r in resyncs] == [("NO_RESUME", None), ("RESUME_REJECTED", CH)]


async def test_gaps_restarts_and_duplicates(rt_server: MockRealtimeServer) -> None:
    async def script(conn: Conn) -> None:
        for seq in (1, 2, 2, 4, 1):
            await conn.send_event(CH, seq, {"eventId": f"e{seq}", "type": "t"})

    rt_server.scripts = [script]
    resyncs: list[Resync] = []
    seen: list[int | None] = []
    client = make_client(rt_server, lambda e: seen.append(e.seq), resyncs=resyncs)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: len(seen) == 4)
    await stop(client, task)
    assert seen == [1, 2, 4, 1]
    assert [r.reason for r in resyncs] == ["NO_RESUME", "GAP", "STREAM_RESTART"]


async def test_lossy_events_are_delivered_without_an_ack(rt_server: MockRealtimeServer) -> None:
    async def script(conn: Conn) -> None:
        await conn.send_event(CH, None, {"signal": "read-state-invalidated"})
        await conn.send_event(CH, 1, {"eventId": "e1", "type": "t"})

    rt_server.scripts = [script]
    seen: list[int | None] = []
    client = make_client(rt_server, lambda e: seen.append(e.seq))
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: seen == [None, 1])
    await rt_server.connections[0].wait_ack(CH, 1)
    await stop(client, task)
    assert rt_server.connections[0].acks == [(CH, 1)]


async def test_unauthenticated_renews_the_token_once(rt_server: MockRealtimeServer) -> None:
    tokens = FakeTokens(["evpa_expired_1", "evpa_test_2"])
    client = make_client(rt_server, lambda e: None, tokens=tokens)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: client.state == "connected")
    await stop(client, task)
    assert tokens.invalidated == ["evpa_expired_1"]
    assert [c.hello["payload"]["credential"] for c in rt_server.connections if c.hello] == [
        "evpa_expired_1",
        "evpa_test_2",
    ]


async def test_after_a_4401_exactly_one_fresh_token_retry_then_fatal(rt_server: MockRealtimeServer) -> None:
    tokens = FakeTokens([f"evpa_revoked_{n}" for n in range(10)])
    client = make_client(rt_server, lambda e: None, tokens=tokens)
    with pytest.raises(RealtimeError) as info:
        await asyncio.wait_for(client.run(), 5)
    assert info.value.code == "UNAUTHENTICATED"
    assert len(rt_server.connections) == 2
    assert tokens.issued == ["evpa_revoked_0", "evpa_revoked_1"]  # the retry used a fresh token


async def test_the_first_reconnect_and_the_4401_retry_are_jittered(rt_server: MockRealtimeServer) -> None:
    """No reconnect storm after a mass disconnect or token invalidation (as in TS and Go)."""

    class HalfRng(random.Random):
        def uniform(self, a: float, b: float) -> float:
            return a + (b - a) / 2

    tokens = FakeTokens(["evpa_expired_1", "evpa_test_2", "evpa_test_3"])
    client = make_client(
        rt_server, lambda e: None, tokens=tokens, rng=HalfRng(), reconnect_base=0.4, reconnect_max=0.4
    )
    sleeps: list[float] = []
    real_sleep = client._sleep

    async def record(seconds: float) -> None:
        sleeps.append(seconds)
        await real_sleep(seconds)

    client._sleep = record  # type: ignore[method-assign]
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: client.state == "connected")
    assert sleeps == [0.2]  # the 4401 retry waited random * base, not 0
    await rt_server.connections[-1].close(1001, "SERVER_SHUTDOWN")
    await wait_until(lambda: len(rt_server.connections) == 3)
    assert sleeps[1] == 0.2  # the FIRST reconnect after a shutdown is jittered too
    await stop(client, task)


async def test_auth_failure_budget_is_configurable(rt_server: MockRealtimeServer) -> None:
    tokens = FakeTokens([f"evpa_revoked_{n}" for n in range(10)])
    client = make_client(rt_server, lambda e: None, tokens=tokens, max_auth_failures=2)
    with pytest.raises(RealtimeError):
        await asyncio.wait_for(client.run(), 5)
    assert len(rt_server.connections) == 3


async def test_frame_too_large_close_is_fatal(rt_server: MockRealtimeServer) -> None:
    async def script(conn: Conn) -> None:
        await conn.close(4413, "FRAME_TOO_LARGE")

    rt_server.scripts = [script]
    client = make_client(rt_server, lambda e: None)
    with pytest.raises(RealtimeError) as info:
        await asyncio.wait_for(client.run(), 5)
    assert info.value.close_code == 4413
    assert len(rt_server.connections) == 1


async def test_protocol_violation_close_is_fatal(rt_server: MockRealtimeServer) -> None:
    async def script(conn: Conn) -> None:
        await conn.close(4400, "PROTOCOL_VIOLATION")

    rt_server.scripts = [script]
    client = make_client(rt_server, lambda e: None)
    with pytest.raises(RealtimeError) as info:
        await asyncio.wait_for(client.run(), 5)
    assert info.value.close_code == 4400


async def test_retryable_closes_reconnect_with_backoff(rt_server: MockRealtimeServer) -> None:
    async def lifetime(conn: Conn) -> None:
        await conn.close(4440, "CONNECTION_LIFETIME_EXCEEDED")

    async def too_slow(conn: Conn) -> None:
        await conn.close(4429, "CONNECTION_TOO_SLOW")

    rt_server.scripts = [lifetime, too_slow]
    client = make_client(rt_server, lambda e: None)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: len(rt_server.connections) == 3 and client.state == "connected")
    await stop(client, task)


async def test_unreachable_server_gives_up_after_max_attempts() -> None:
    server = await MockRealtimeServer().start()
    url = server.url
    await server.stop()
    client = RealtimeClient(
        tokens=FakeTokens(),
        url=url,
        channels=[CH],
        handler=lambda e: None,
        reconnect_base=0.0,
        reconnect_max=0.0,
        max_reconnect_attempts=2,
        open_timeout=1.0,
    )
    with pytest.raises(RealtimeError, match="gave up"):
        await asyncio.wait_for(client.run(), 10)


async def test_heartbeat_pings_and_replaces_a_silent_connection(rt_server: MockRealtimeServer) -> None:
    client = make_client(rt_server, lambda e: None, heartbeat_interval=0.1, heartbeat_grace=0.1)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: any(f["type"] == "ping" for c in rt_server.connections for f in c.frames))
    assert len(rt_server.connections) == 1  # pongs keep a live connection

    rt_server.respond_to_ping = False
    await wait_until(lambda: len(rt_server.connections) >= 2, timeout=5)
    await stop(client, task)


async def test_connection_is_rotated_before_the_token_expires(rt_server: MockRealtimeServer) -> None:
    tokens = FakeTokens(expires_in=61.2)
    client = make_client(
        rt_server,
        lambda e: None,
        tokens=tokens,
        token_rotation_margin=60.0,
        reconnect_base=5.0,
        reconnect_max=5.0,
    )
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: len(rt_server.connections) >= 2 and client.state == "connected", timeout=5)
    await stop(client, task)
    old, new = rt_server.connections[0], rt_server.connections[1]
    assert new.hello is not None
    assert new.hello["payload"]["resume"]["token"] == old.connection_ref


async def test_denied_subscription_requests_a_resync_and_stops_when_nothing_is_held(
    rt_server: MockRealtimeServer,
) -> None:
    """Every channel denied: report it, then stop (the TypeScript and Go SDKs do the same) — no reconnect
    loop."""
    rt_server.grant = lambda channel: False
    resyncs: list[Resync] = []
    client = make_client(rt_server, lambda e: None, resyncs=resyncs)
    with pytest.raises(RealtimeError) as info:
        await asyncio.wait_for(client.run(), 5)
    assert info.value.code == "SUBSCRIPTION_DENIED"
    assert [(r.reason, r.channel) for r in resyncs][-1] == ("SUBSCRIPTION_DENIED", CH)
    assert client.state == "stopped"
    assert len(rt_server.connections) == 1


async def test_subscription_revoked_resyncs_resubscribes_once_paced_and_restores(
    rt_server: MockRealtimeServer,
) -> None:
    """The same rules as the browser realtime client and the TypeScript/Go SDKs."""

    async def script(conn: Conn) -> None:
        await conn.send_event(CH, 1, {"eventId": "e1", "type": "t"})
        await conn.wait_ack(CH, 1)
        await conn.send_error("SUBSCRIPTION_REVOKED", f"channel '{CH}' access withdrawn", channel=CH)

    rt_server.scripts = [script]
    resyncs: list[Resync] = []
    client = make_client(rt_server, lambda e: None, resyncs=resyncs)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: any(r.reason == "SUBSCRIPTION_REVOKED" for r in resyncs))
    assert CH not in client.cursors  # the server's position for it is gone
    loop = asyncio.get_running_loop()
    revoked_at = loop.time()
    await wait_until(lambda: any(r.reason == "SUBSCRIPTION_RESTORED" for r in resyncs), timeout=5)
    assert loop.time() - revoked_at >= 0.9  # paced: 1 s for the first drop
    subscribes = [f for f in rt_server.connections[0].frames if f["type"] == "subscribe"]
    assert len(subscribes) == 2
    assert len(rt_server.connections) == 1  # the connection itself was never touched
    await stop(client, task)
    reasons = [r.reason for r in resyncs if r.channel == CH]
    assert reasons[-2:] == ["SUBSCRIPTION_REVOKED", "SUBSCRIPTION_RESTORED"]


async def test_subscription_revoked_then_denied_stops_with_subscription_denied(
    rt_server: MockRealtimeServer,
) -> None:
    def grant(channel: str) -> bool:
        # The first subscribe of the connection is granted; the re-subscribe after the revocation is denied.
        conn = rt_server.connections[-1]
        return sum(1 for frame in conn.frames if frame["type"] == "subscribe") <= 1

    async def script(conn: Conn) -> None:
        await conn.send_error("SUBSCRIPTION_REVOKED", f"channel '{CH}' access withdrawn", channel=CH)

    rt_server.grant = grant
    rt_server.scripts = [script]
    resyncs: list[Resync] = []
    client = make_client(rt_server, lambda e: None, resyncs=resyncs)
    with pytest.raises(RealtimeError) as info:
        await asyncio.wait_for(client.run(), 6)
    assert info.value.code == "SUBSCRIPTION_DENIED"
    assert [r.reason for r in resyncs if r.channel == CH][-2:] == [
        "SUBSCRIPTION_REVOKED",
        "SUBSCRIPTION_DENIED",
    ]
    assert len(rt_server.connections) == 1


async def test_a_revocation_for_a_channel_not_held_is_ignored(rt_server: MockRealtimeServer) -> None:
    other = "partner:application:cm0appl1cat10n00000000002"

    async def script(conn: Conn) -> None:
        await conn.send_error("SUBSCRIPTION_REVOKED", f"channel '{other}' access withdrawn", channel=other)
        await conn.send_event(CH, 1, {"eventId": "e1", "type": "t"})

    rt_server.scripts = [script]
    resyncs: list[Resync] = []
    seen: list[int | None] = []
    client = make_client(rt_server, lambda e: seen.append(e.seq), resyncs=resyncs)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: seen == [1])
    await stop(client, task)
    assert not any(r.reason == "SUBSCRIPTION_REVOKED" for r in resyncs)


async def test_handler_failure_stops_the_client_without_acking(rt_server: MockRealtimeServer) -> None:
    async def script(conn: Conn) -> None:
        await conn.send_event(CH, 1, {"eventId": "e1", "type": "t"})

    rt_server.scripts = [script]

    def handler(event: RealtimeEvent) -> None:
        raise LookupError("crm down")

    client = make_client(rt_server, handler)
    with pytest.raises(LookupError, match="crm down"):
        await asyncio.wait_for(client.run(), 5)
    assert rt_server.connections[0].acks == []


async def test_stop_during_a_handler_still_acks_then_returns(rt_server: MockRealtimeServer) -> None:
    entered = asyncio.Event()
    release = asyncio.Event()

    async def script(conn: Conn) -> None:
        await conn.send_event(CH, 1, {"eventId": "e1", "type": "t"})

    rt_server.scripts = [script]

    async def handler(event: RealtimeEvent) -> None:
        entered.set()
        await release.wait()

    client = make_client(rt_server, handler)
    task = asyncio.ensure_future(client.run())
    await asyncio.wait_for(entered.wait(), 5)
    client.stop()
    release.set()
    await asyncio.wait_for(task, 5)
    assert rt_server.connections[0].acks == [(CH, 1)]
    assert client.state == "stopped"


def test_url_and_channel_validation() -> None:
    tokens = FakeTokens()
    with pytest.raises(ConfigurationError, match="query"):
        RealtimeClient(
            tokens=tokens, url="wss://api.example.com/realtime?token=x", channels=[CH], handler=lambda e: None
        )
    with pytest.raises(ConfigurationError):
        RealtimeClient(
            tokens=tokens, url="https://api.example.com/realtime", channels=[CH], handler=lambda e: None
        )
    with pytest.raises(ConfigurationError):
        RealtimeClient(
            tokens=tokens, url="wss://api.example.com/realtime", channels=["bad"], handler=lambda e: None
        )


# ── resume by feed cursor, upgrade 503 + Retry-After, closes without a reason ──────────────────────────


def recording_sleeps(client: RealtimeClient) -> list[float]:
    """Record every reconnect delay the client asks for, sleeping only briefly."""
    sleeps: list[float] = []
    real_sleep = client._sleep

    async def record(seconds: float) -> None:
        sleeps.append(seconds)
        await real_sleep(min(seconds, 0.01))

    client._sleep = record  # type: ignore[method-assign]
    return sleeps


async def test_resume_presents_the_feed_cursor_and_needs_no_catch_up(rt_server: MockRealtimeServer) -> None:
    """The server replays from the cursor whatever the token's fate: a refused token is not a hole (rule
    11)."""

    async def first(conn: Conn) -> None:
        await conn.send_event(CH, 1, {"eventId": "evt_1", "type": "message.received", "cursor": "c1.a.t"})
        await conn.send_event(CH, 2, {"eventId": "evt_2", "type": "message.sent", "cursor": "c1.b.t"})
        await conn.wait_ack(CH, 2)
        await conn.close(1001, "SERVER_SHUTDOWN")

    async def second(conn: Conn) -> None:
        await conn.send_event(CH, 3, {"eventId": "evt_3", "type": "message.read", "cursor": "c1.c.t"})

    rt_server.scripts = [first, second]
    rt_server.resume_policy = lambda conn, req: (
        {"attempted": True, "ok": False, "reason": "unknown_token"}
        if req
        else {"attempted": False, "ok": False}
    )
    seen: list[int | None] = []
    resyncs: list[Resync] = []
    client = make_client(rt_server, lambda e: seen.append(e.seq), resyncs=resyncs)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: len(rt_server.connections) == 2 and (CH, 3) in rt_server.connections[1].acks)
    await stop(client, task)

    old, new = rt_server.connections
    assert new.hello is not None
    assert new.hello["payload"]["resume"] == {
        "token": old.connection_ref,
        "cursors": [{"channel": CH, "seq": 2, "cursor": "c1.b.t"}],
        "supersede": True,
    }
    assert seen == [1, 2, 3]
    assert [r.reason for r in resyncs] == ["NO_RESUME"]  # no RESUME_REFUSED catch-up: the cursor carried it
    assert client.feed_cursors == {CH: "c1.c.t"}
    assert client.cursors == {CH: 3}


async def test_an_accepted_resume_never_vouches_a_sourced_channel(rt_server: MockRealtimeServer) -> None:
    async def first(conn: Conn) -> None:
        await conn.send_event(CH, 1, {"eventId": "evt_1", "type": "t", "cursor": "c1.a.t"})
        await conn.wait_ack(CH, 1)
        await conn.close(1001)

    rt_server.scripts = [first]
    rt_server.resume_policy = lambda conn, req: (
        {"attempted": True, "ok": True, "channels": []} if req else {"attempted": False, "ok": False}
    )
    resyncs: list[Resync] = []
    client = make_client(rt_server, lambda e: None, resyncs=resyncs)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: len(rt_server.connections) == 2 and client.state == "connected")
    await asyncio.sleep(0.05)
    await stop(client, task)
    assert [r.reason for r in resyncs] == ["NO_RESUME"]  # not RESUME_UNVOUCHED


async def test_a_rejected_cursor_is_dropped_and_the_feed_takes_over(rt_server: MockRealtimeServer) -> None:
    async def first(conn: Conn) -> None:
        await conn.send_event(CH, 1, {"eventId": "evt_1", "type": "t", "cursor": "c1.old.t"})
        await conn.wait_ack(CH, 1)
        await conn.close(1001)

    async def second(conn: Conn) -> None:
        await conn.send_error(
            "RESUME_REJECTED", f"channel '{CH}' resume cursor is past the feed retention", channel=CH
        )
        await conn.close(1001)

    rt_server.scripts = [first, second]
    resyncs: list[Resync] = []
    client = make_client(rt_server, lambda e: None, resyncs=resyncs)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: len(rt_server.connections) == 3 and client.state == "connected")
    await stop(client, task)
    assert ("RESUME_REJECTED", CH) in [(r.reason, r.channel) for r in resyncs]
    third = rt_server.connections[2].hello
    assert third is not None
    assert third["payload"]["resume"]["cursors"] == [{"channel": CH, "seq": 0}]  # no cursor any more
    assert client.feed_cursors == {}


async def test_an_upgrade_503_is_retried_after_retry_after_with_the_same_resume(
    rt_server: MockRealtimeServer,
) -> None:
    """Capacity 503 at the upgrade — retried (never an auth failure), Retry-After honoured
    as a floor plus one jittered base step, the same resume request presented; retried indefinitely by
    default."""

    async def first(conn: Conn) -> None:
        await conn.send_event(CH, 1, {"eventId": "evt_1", "type": "t", "cursor": "c1.a.t"})
        await conn.wait_ack(CH, 1)
        rt_server.upgrade_refusals = [(503, {"Retry-After": "2"})] * 4 + [(429, {})]
        await conn.close(1001, "SERVER_SHUTDOWN")

    rt_server.scripts = [first]
    tokens = FakeTokens()
    client = make_client(rt_server, lambda e: None, tokens=tokens, reconnect_base=0.5, reconnect_max=0.5)
    sleeps = recording_sleeps(client)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: len(rt_server.connections) == 2 and client.state == "connected", timeout=10)
    await stop(client, task)

    assert rt_server.upgrade_attempts == 7  # 1 accepted, 5 refused, 1 accepted
    assert tokens.invalidated == []  # a refused upgrade is never an authentication rejection
    retry_after_waits = [s for s in sleeps if s >= 2.0]
    assert len(retry_after_waits) == 4
    assert all(2.0 <= s <= 2.5 for s in retry_after_waits)
    old, new = rt_server.connections
    assert new.hello is not None
    assert new.hello["payload"]["resume"] == {
        "token": old.connection_ref,
        "cursors": [{"channel": CH, "seq": 1, "cursor": "c1.a.t"}],
        "supersede": True,
    }


async def test_a_hello_over_the_connection_limit_waits_retry_after_seconds_with_the_same_resume(
    rt_server: MockRealtimeServer,
) -> None:
    """SUBSCRIPTION_LIMIT_EXCEEDED with ``retryAfterSeconds``, then close 1001: retried (never fatal, never an
    authentication failure), the hint honoured as a floor plus one jittered base step, the same resume
    presented."""

    async def first(conn: Conn) -> None:
        await conn.send_event(CH, 1, {"eventId": "evt_1", "type": "t", "cursor": "c1.a.t"})
        await conn.wait_ack(CH, 1)
        rt_server.hello_limit_refusals = [2]
        await conn.close(1001, "SERVER_SHUTDOWN")

    rt_server.scripts = [first]
    tokens = FakeTokens()
    client = make_client(rt_server, lambda e: None, tokens=tokens, reconnect_base=0.5, reconnect_max=0.5)
    sleeps = recording_sleeps(client)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: len(rt_server.connections) == 3 and client.state == "connected", timeout=10)
    await stop(client, task)

    assert tokens.invalidated == []
    assert [s for s in sleeps if s >= 2.0]
    assert all(2.0 <= s <= 2.5 for s in sleeps if s >= 2.0)
    _old, _refused, new = rt_server.connections
    assert new.hello is not None
    assert new.hello["payload"]["resume"]["cursors"] == [{"channel": CH, "seq": 1, "cursor": "c1.a.t"}]


async def test_a_retry_after_beyond_the_bound_is_clamped_not_fatal(rt_server: MockRealtimeServer) -> None:
    rt_server.upgrade_refusals = [(503, {"Retry-After": "86400"})]
    client = make_client(rt_server, lambda e: None, max_retry_after=3.0)
    sleeps = recording_sleeps(client)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: client.state == "connected")
    await stop(client, task)
    assert 3.0 <= sleeps[0] <= 3.01


async def test_a_4401_without_a_reason_renews_the_token_once(rt_server: MockRealtimeServer) -> None:
    """Rule 13: the WebTransport edge may drop SESSION_REVOKED and the reason — the code alone decides."""

    async def revoked(conn: Conn) -> None:
        await conn.close(4401)

    rt_server.scripts = [revoked]
    tokens = FakeTokens()
    client = make_client(rt_server, lambda e: None, tokens=tokens)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: len(rt_server.connections) == 2 and client.state == "connected")
    await stop(client, task)
    assert tokens.invalidated == ["evpa_test_1"]
    second = rt_server.connections[1].hello
    assert second is not None
    assert second["payload"]["credential"] == "evpa_test_2"


async def test_closes_without_a_reason_or_a_close_frame_reconnect(rt_server: MockRealtimeServer) -> None:
    async def bare_close(conn: Conn) -> None:
        await conn.close(1011)

    async def dropped(conn: Conn) -> None:
        conn.ws.transport.abort()  # no close frame at all

    rt_server.scripts = [bare_close, dropped]
    tokens = FakeTokens()
    client = make_client(rt_server, lambda e: None, tokens=tokens)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: len(rt_server.connections) == 3 and client.state == "connected")
    await stop(client, task)
    assert tokens.invalidated == []


async def test_a_401_at_the_upgrade_is_retried_never_treated_as_an_auth_rejection(
    rt_server: MockRealtimeServer,
) -> None:
    """The refused-upgrade check of the parity notes (Node 22's WebSocket hung on it): the attempt ENDS, the
    token is kept and reconnection continues — the credential travels in hello, so an HTTP refusal says
    nothing of it."""
    rt_server.upgrade_refusals = [(401, {}), (503, {"Retry-After": "1"}), (401, {})]
    tokens = FakeTokens()
    client = make_client(rt_server, lambda e: None, tokens=tokens)
    sleeps = recording_sleeps(client)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: client.state == "connected", timeout=10)
    await stop(client, task)
    assert rt_server.upgrade_attempts == 4
    assert tokens.invalidated == []
    assert tokens.issued == ["evpa_test_1"]
    assert len(sleeps) == 3
    assert 1.0 <= sleeps[1] <= 1.01  # the 503's Retry-After as the floor


async def test_a_malformed_resume_replays_nothing_and_owes_a_catch_up(rt_server: MockRealtimeServer) -> None:
    """The server refuses to parse a malformed resume before it stashes any cursor: nothing is replayed."""

    async def first(conn: Conn) -> None:
        await conn.send_event(CH, 1, {"eventId": "evt_1", "type": "t", "cursor": "c1.a.t"})
        await conn.wait_ack(CH, 1)
        await conn.close(1001)

    rt_server.scripts = [first]
    rt_server.resume_policy = lambda conn, req: (
        {"attempted": True, "ok": False, "reason": "malformed"} if req else {"attempted": False, "ok": False}
    )
    resyncs: list[Resync] = []
    client = make_client(rt_server, lambda e: None, resyncs=resyncs)
    task = asyncio.ensure_future(client.run())
    await wait_until(lambda: len(rt_server.connections) == 2 and client.state == "connected")
    await asyncio.sleep(0.05)
    await stop(client, task)
    assert [(r.reason, r.detail) for r in resyncs] == [("NO_RESUME", ""), ("RESUME_REFUSED", "malformed")]
    assert client.cursors == {}


async def test_an_auth_error_while_renewing_the_token_stops_the_client(rt_server: MockRealtimeServer) -> None:
    """A token that cannot be obtained (revoked credentials) ends run() with the error and state "stopped"."""

    class RefusingTokens(FakeTokens):
        async def get_token(self) -> str:
            raise AuthError("invalid_client", status=401, code="invalid_client")

    client = make_client(rt_server, lambda e: None, tokens=RefusingTokens())
    states: list[str] = []
    client._on_state = states.append
    with pytest.raises(AuthError):
        await asyncio.wait_for(client.run(), 5)
    assert client.state == "stopped"
    assert states[-1] == "stopped"
    assert rt_server.connections == []


async def test_an_application_revoked_mid_session_ends_in_the_stopped_state(
    rt_server: MockRealtimeServer,
) -> None:
    """Revocation while connected: the server sends SESSION_REVOKED and closes 4401; the one fresh-token retry
    finds
    the client credentials refused (the application is revoked), so run() raises — and state is "stopped", not
    "connected"."""

    class RevokedTokens(FakeTokens):
        revoked = False

        async def get_token(self) -> str:
            if self.revoked:
                raise AuthError("the application is revoked", status=401, code="invalid_client")
            return await super().get_token()

    tokens = RevokedTokens()

    async def revoke(conn: Conn) -> None:
        await conn.send_event(CH, 1, {"eventId": "evt_1", "type": "message.received", "cursor": "c1.a.t"})
        await conn.wait_ack(CH, 1)
        tokens.revoked = True
        await conn.send_error("SESSION_REVOKED", "the application was revoked")
        await conn.close(4401)

    rt_server.scripts = [revoke]
    states: list[str] = []
    client = make_client(rt_server, lambda e: None, tokens=tokens, on_state=states.append)
    with pytest.raises(AuthError):
        await asyncio.wait_for(client.run(), 5)
    assert "connected" in states
    assert client.state == "stopped"
    assert states[-1] == "stopped"
    assert tokens.invalidated == ["evpa_test_1"]  # the revoked session's token was dropped first


async def test_every_terminal_path_ends_in_the_stopped_state(rt_server: MockRealtimeServer) -> None:
    """A fatal close, a failing resync callback and cancellation all leave state "stopped"."""

    async def fatal(conn: Conn) -> None:
        await conn.close(4400)

    rt_server.scripts = [fatal]
    client = make_client(rt_server, lambda e: None)
    with pytest.raises(RealtimeError):
        await asyncio.wait_for(client.run(), 5)
    assert client.state == "stopped"

    def failing_resync(resync: Resync) -> None:
        raise RuntimeError("observer bug")

    broken = RealtimeClient(
        tokens=FakeTokens(),
        url=rt_server.url,
        channels=[CH],
        handler=lambda e: None,
        on_resync=failing_resync,
    )
    with pytest.raises(RuntimeError, match="observer bug"):
        await asyncio.wait_for(broken.run(), 5)
    assert broken.state == "stopped"

    idle = make_client(rt_server, lambda e: None)
    task = asyncio.ensure_future(idle.run())
    await wait_until(lambda: idle.state == "connected")
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert idle.state == "stopped"
