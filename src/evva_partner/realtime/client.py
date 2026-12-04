"""Realtime WebSocket client for a partner application (server-side; asyncio).

Speaks the EXISTING realtime protocol (see :mod:`evva_partner.realtime.protocol`):

1. connect to ``wss://api.<domain>/realtime`` with no query string, no ``Origin`` and no cookie: the
   server refuses a query string (so a token never lands in an access log) and the credential travels in
   the first frame;
2. ``hello {credential: <access token>, principal: "application", resume?}`` -> ``welcome {connectionRef,
   resume}`` (``principal`` selects the application branch); the ``connectionRef`` is the next resume
   token;
3. ``subscribe {channels}`` (at most 32 per frame) -> ``subscribed {granted, denied}``; the default
   channel is ``partner:application:<applicationId>``;
4. ``event`` frames go to your handler one at a time, in order; the cumulative ``ack {channel, seq}`` is
   sent only AFTER the handler returned (the browser client acks on receipt; a durable consumer cannot);
5. a ``ping`` every 25 s; a connection silent for longer than the interval plus a grace period is
   dropped and replaced;
6. reconnect with full-jitter backoff (0.5 s * 2^n, capped at 30 s), presenting the previous
   ``connectionRef`` and the last acknowledged ``seq`` per channel as a resume request
   (``supersede: true``);
7. the access token is renewed before every reconnect, and the connection is proactively replaced
   shortly before the token expires (``rotation``), so the server's revalidation never has to cut it;
8. whenever delivery may have a hole (a refused resume, ``RESUME_REJECTED`` for a channel, a channel the
   accepted resume did not vouch for, a gap in the connection's ``seq`` or a stream restart, a denied or
   revoked subscription, a connection that started without resume) ``on_resync`` is called. Realtime is the
   low-latency path; the durable feed is the record. :class:`evva_partner.PartnerEventStream` wires
   ``on_resync`` to an immediate feed catch-up;
9. ``SUBSCRIPTION_REVOKED`` (the server re-checked the grant behind a held channel and dropped it) ->
   the channel is no longer held and its cursor is gone, ``on_resync(SUBSCRIPTION_REVOKED)`` at once, and ONE
   re-subscribe paced by the channel's drops on this connection (1 s, 2 s, 4 s ... 30 s): granted ->
   ``on_resync(SUBSCRIPTION_RESTORED)``; denied -> as below. Mirrors the browser realtime client;
10. a denied channel is reported (``on_resync(SUBSCRIPTION_DENIED)``) and not asked again on this connection;
    when EVERY channel is denied the client stops with ``RealtimeError(code="SUBSCRIPTION_DENIED")`` instead
    of idling connected (the event stream then continues on the feed alone);
11. RESUME BY FEED CURSOR (asyncapi 1.3.0 "Application resume"): every application event
    carries its feed ``cursor``; the client remembers the cursor of the last event it HANDLED and acked on
    each channel and presents it in ``hello.resume.cursors[].cursor`` beside the ``seq``. The server replays
    the durable journal after that cursor — re-filtered by today's grants — and continues at ``seq + 1``
    WHATEVER the resume token's fate (a sourced channel is never in ``welcome.resume.channels``). So for a
    channel resumed by cursor neither a refused token nor its absence from the vouched list owes a feed
    catch-up; its only gap signal is an ``error`` ``RESUME_REJECTED`` naming it (cursor invalid, past
    retention, or too far behind), which drops the cursor and calls ``on_resync`` as rule 8 says;
12. an HTTP refusal of the WebSocket UPGRADE (``503`` + ``Retry-After`` when the server's realtime
    capacity is full, or any other non-101 answer) is a transient, retryable outcome — NEVER an authentication
    rejection: the next attempt waits at least ``Retry-After`` (plus a jitter of one base step, the backoff
    contract of every SDK) and presents the SAME resume request; ``max_reconnect_attempts=None`` (the default)
    retries indefinitely;
13. a close without a text reason (an empty WebSocket reason, or no close frame at all — e.g. a dropped TCP
    connection, or the WebTransport edge's bare session close) is judged by its code alone: 4401 renews the
    token once (rule above), every other code reconnects.

Parity: rules 8-10 are the TypeScript, Go and PHP SDKs' as well; the resync reasons map one-to-one.

Close codes 4400 (protocol violation), 4406 (unsupported version) and 4413 (frame too large; the
server's contract marks it non-retryable) are fatal. 4401 / ``UNAUTHENTICATED`` / ``SESSION_REVOKED``
drop the cached token and reconnect exactly once with a fresh one; a second refusal in a row is fatal
(the same rule as the TypeScript SDK). A handler exception stops the client and propagates from
:meth:`RealtimeClient.run` (the event is not acked).
"""

from __future__ import annotations

import asyncio
import contextlib
import inspect
import itertools
import logging
import random
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol
from urllib.parse import urlsplit

from websockets.asyncio.client import ClientConnection, connect
from websockets.exceptions import ConnectionClosed, InvalidHandshake, InvalidStatus, InvalidURI

from .. import contract
from ..errors import ConfigurationError, NetworkError, RateLimitedError, RealtimeError, ServerError
from ..events.model import Event, EventParseError, parse_event
from ..retry import parse_retry_after
from .protocol import Frame, build_client_frame, parse_server_frame, serialize

logger = logging.getLogger("evva_partner.realtime")


class TokenSource(Protocol):
    """What the realtime client needs from a token manager (``AsyncTokenManager`` satisfies it)."""

    async def get_token(self) -> str: ...

    async def invalidate(self, token: str | None = None) -> None: ...

    def expires_in(self) -> float | None: ...


@dataclass(frozen=True)
class RealtimeEvent:
    """One ``event`` frame. ``payload`` is opaque to the transport; on the application channel it is the
    event envelope v1, available parsed as :attr:`event`."""

    channel: str
    seq: int | None
    payload: dict[str, Any]
    frame_id: str
    correlation_id: str | None

    @property
    def event(self) -> Event | None:
        try:
            return parse_event(self.payload)
        except EventParseError:
            return None


@dataclass(frozen=True)
class Resync:
    """Delivery on ``channel`` (every channel when ``None``) may have missed events, because of ``reason``."""

    reason: str
    channel: str | None = None
    detail: str = ""


RealtimeHandler = Callable[[RealtimeEvent], Awaitable[None] | None]
ResyncHandler = Callable[[Resync], Awaitable[None] | None]

RESYNC_NO_RESUME = "NO_RESUME"
RESYNC_RESUME_REFUSED = "RESUME_REFUSED"
RESYNC_RESUME_UNVOUCHED = "RESUME_UNVOUCHED"
RESYNC_RESUME_REJECTED = "RESUME_REJECTED"
RESYNC_GAP = "GAP"
RESYNC_STREAM_RESTART = "STREAM_RESTART"
RESYNC_SUBSCRIPTION_DENIED = "SUBSCRIPTION_DENIED"
RESYNC_SUBSCRIPTION_REVOKED = "SUBSCRIPTION_REVOKED"
RESYNC_SUBSCRIPTION_RESTORED = "SUBSCRIPTION_RESTORED"


class _HandlerFailed(Exception):
    def __init__(self, cause: BaseException) -> None:
        super().__init__(str(cause))
        self.cause = cause


@dataclass
class _SessionEnd:
    welcomed: bool = False
    auth_failed: bool = False
    rotate: bool = False
    close_code: int | None = None
    detail: str = ""
    #: The HTTP status of a refused upgrade (no WebSocket was opened) and its ``Retry-After`` (rule 12).
    upgrade_status: int | None = None
    retry_after: float | None = None


@dataclass
class _ChannelState:
    granted: bool = False
    #: Highest seq handed to the handler AND acked. ``None`` = no baseline (accept the next seq as it comes).
    acked: int | None = None
    held_before: bool = False
    pending_resync: list[Resync] = field(default_factory=list)
    #: Denied on the current connection: not asked again until the next one (the browser client's rule).
    denied: bool = False
    #: SUBSCRIPTION_REVOKED drops on the current connection — paces the one re-subscribe each earns.
    revocations: int = 0
    #: A revoked channel's re-subscribe is outstanding: a grant owes SUBSCRIPTION_RESTORED.
    awaiting_regrant: bool = False
    #: The feed ``cursor`` of the last event handled and acked here (rule 11) — presented on resume.
    cursor: str | None = None


async def _call(callback: Callable[..., Any] | None, *args: Any) -> None:
    if callback is None:
        return
    result = callback(*args)
    if inspect.isawaitable(result):
        await result


class RealtimeClient:
    """A self-healing realtime subscription for one application. Run it with ``await client.run()``."""

    def __init__(
        self,
        *,
        tokens: TokenSource,
        url: str,
        channels: Sequence[str],
        handler: RealtimeHandler,
        on_resync: ResyncHandler | None = None,
        on_state: Callable[[str], None] | None = None,
        user_agent: str | None = None,
        heartbeat_interval: float = contract.DEFAULT_HEARTBEAT_INTERVAL_SECONDS,
        heartbeat_grace: float = 10.0,
        handshake_timeout: float = contract.DEFAULT_HANDSHAKE_TIMEOUT_SECONDS,
        open_timeout: float = 10.0,
        reconnect_base: float = contract.DEFAULT_RECONNECT_BASE_SECONDS,
        reconnect_max: float = contract.DEFAULT_RECONNECT_MAX_SECONDS,
        token_rotation_margin: float = 60.0,
        max_connection_lifetime: float = contract.DEFAULT_MAX_CONNECTION_LIFETIME_SECONDS,
        max_auth_failures: int = 1,
        max_reconnect_attempts: int | None = None,
        max_retry_after: float = 300.0,
        max_inbound_bytes: int = 1024 * 1024,
        connect_factory: Callable[..., Any] = connect,
        rng: random.Random | None = None,
    ) -> None:
        parts = urlsplit(url)
        if parts.scheme not in ("wss", "ws") or not parts.netloc:
            raise ConfigurationError("realtime url must be ws(s)://host/realtime")
        if parts.query or parts.fragment or "?" in url:
            raise ConfigurationError("realtime url must not carry a query string (the server refuses it)")
        if not channels:
            raise ConfigurationError("at least one channel is required")
        for channel in channels:
            if not channel or len(channel) > contract.MAX_CHANNEL_REF_LENGTH or channel.count(":") != 2:
                raise ConfigurationError(
                    f"malformed channel {channel!r} (expected <domain>:<resource>:<ref>)"
                )
        self.url = url
        self._tokens = tokens
        self._channels: dict[str, _ChannelState] = {c: _ChannelState() for c in dict.fromkeys(channels)}
        self._handler = handler
        self._on_resync = on_resync
        self._on_state = on_state
        self._user_agent = user_agent
        self._heartbeat_interval = heartbeat_interval
        self._heartbeat_grace = heartbeat_grace
        self._handshake_timeout = handshake_timeout
        self._open_timeout = open_timeout
        self._reconnect_base = reconnect_base
        self._reconnect_max = reconnect_max
        self._rotation_margin = token_rotation_margin
        self._lifetime = max_connection_lifetime
        self._max_auth_failures = max_auth_failures
        self._max_reconnect_attempts = max_reconnect_attempts
        # A refused upgrade's Retry-After is honoured up to this many seconds; a longer one is clamped,
        # never a reason to give up: the client keeps restoring the connection and its subscriptions.
        self._max_retry_after = max_retry_after
        self._max_inbound_bytes = max_inbound_bytes
        self._connect = connect_factory
        self._rng = rng or random.Random()
        self._frame_ids = itertools.count(1)
        self._stop = asyncio.Event()
        self._ws: ClientConnection | None = None
        self._handling = False
        self._last_inbound = 0.0
        self._rotate_requested = False
        self._closing: asyncio.Future[None] | None = None
        self._revoked_resubscribes: dict[str, asyncio.Task[None]] = {}
        #: Channels whose last hello presented a feed cursor (rule 11): their continuity is the server's
        #: replay.
        self._resumed_by_cursor: set[str] = set()
        #: The previous connection's ``connectionRef`` — this client's resume token.
        self.resume_token: str | None = None
        self.state = "idle"
        self.connections = 0

    # ── public ─────────────────────────────────────────────────────────────────────────────────────

    @property
    def cursors(self) -> dict[str, int]:
        """Last acknowledged ``seq`` per channel (what a resume presents)."""
        return {c: s.acked for c, s in self._channels.items() if s.acked is not None}

    @property
    def feed_cursors(self) -> dict[str, str]:
        """The feed ``cursor`` of the last event handled per channel (rule 11) — also presented on resume."""
        return {c: s.cursor for c, s in self._channels.items() if s.cursor is not None}

    def stop(self) -> None:
        """Stop after the in-flight handler (its ack is still sent); ``run`` then returns."""
        self._stop.set()
        ws = self._ws
        if ws is not None and not self._handling:
            self._closing = asyncio.ensure_future(
                ws.close(code=contract.WS_CLOSE_CODES["CLIENT_CLOSED"], reason="client stop")
            )

    async def run(self) -> None:
        """Connect, subscribe, deliver and reconnect until :meth:`stop` or a fatal error.

        However it ends — :meth:`stop`, a fatal close, a refused token renewal after the application was
        revoked, a handler's exception, cancellation — :attr:`state` is ``"stopped"`` when ``run`` returns or
        raises.
        """
        try:
            await self._run()
        finally:
            self._set_state("stopped")

    async def _run(self) -> None:
        attempt = 0
        auth_failures = 0
        while not self._stop.is_set():
            try:
                token = await self._tokens.get_token()
            except (NetworkError, ServerError, RateLimitedError) as exc:
                attempt += 1
                self._check_attempts(attempt, f"token renewal failed: {exc}")
                await self._sleep(self._backoff(attempt))
                continue
            except BaseException:
                # Any other failure to obtain a token (an AuthError for revoked or wrong client credentials, a
                # configuration error, cancellation) ends the client: the reported state must say so.
                self._set_state("stopped")
                raise
            try:
                end = await self._connect_once(token)
            except _HandlerFailed as failed:
                self._set_state("stopped")
                raise failed.cause from None
            except RealtimeError:
                # Fatal decisions taken during a session (every channel denied, unsupported protocol version).
                self._set_state("stopped")
                raise
            if self._stop.is_set():
                break
            if end.welcomed:
                attempt = 0
                if not end.auth_failed:
                    auth_failures = 0
            if end.auth_failed:
                auth_failures += 1
                await self._tokens.invalidate(token)
                if auth_failures > self._max_auth_failures:
                    self._set_state("stopped")
                    raise RealtimeError(
                        f"realtime authentication refused {auth_failures} times: {end.detail}",
                        close_code=end.close_code,
                        code="UNAUTHENTICATED",
                    )
                # Jittered too — a mass token invalidation answers every client 4401 at
                # once, and an un-jittered retry would bring them all back in one instant. One base step,
                # full jitter.
                await self._sleep(self._backoff(1))
                continue
            if (
                end.close_code in contract.NON_RETRYABLE_CLOSE_CODES
                and end.close_code != contract.WS_CLOSE_CODES["UNAUTHENTICATED"]
            ):
                self._set_state("stopped")
                raise RealtimeError(
                    f"realtime connection closed fatally: {end.detail}", close_code=end.close_code
                )
            if end.rotate:
                continue
            attempt += 1
            self._check_attempts(attempt, end.detail)
            delay = self._backoff(attempt)
            if end.retry_after is not None:
                # Rule 12: Retry-After is a FLOOR plus a full jitter of one base step.
                delay = min(end.retry_after, self._max_retry_after) + self._rng.uniform(
                    0.0, self._reconnect_base
                )
            self._set_state("reconnecting")
            logger.info(
                "evva_partner realtime: reconnecting in %.2fs (close=%s %s)",
                delay,
                end.close_code,
                end.detail,
            )
            await self._sleep(delay)
        self._set_state("stopped")

    # ── connection ─────────────────────────────────────────────────────────────────────────────────

    def _check_attempts(self, attempt: int, detail: str) -> None:
        if self._max_reconnect_attempts is not None and attempt > self._max_reconnect_attempts:
            self._set_state("stopped")
            raise RealtimeError(f"realtime gave up after {attempt - 1} reconnect attempts: {detail}")

    def _backoff(self, attempt: int) -> float:
        ceiling = min(self._reconnect_max, self._reconnect_base * (2 ** max(0, attempt - 1)))
        return self._rng.uniform(0.0, ceiling)

    async def _sleep(self, seconds: float) -> None:
        with contextlib.suppress(asyncio.TimeoutError):
            await asyncio.wait_for(self._stop.wait(), timeout=seconds)

    def _set_state(self, state: str) -> None:
        if state != self.state:
            self.state = state
            if self._on_state is not None:
                try:
                    self._on_state(state)
                except Exception:  # an observer must not break delivery
                    logger.exception("evva_partner realtime: on_state callback failed")

    def _next_frame_id(self) -> str:
        return f"c-{next(self._frame_ids)}"

    async def _connect_once(self, token: str) -> _SessionEnd:
        self._set_state("connecting")
        try:
            # No Origin, no cookie, no Authorization header and no query string: the credential is the hello.
            async with self._connect(
                self.url,
                origin=None,
                user_agent_header=self._user_agent,
                open_timeout=self._open_timeout,
                ping_interval=None,
                max_size=self._max_inbound_bytes,
            ) as ws:
                self._ws = ws
                self.connections += 1
                try:
                    return await self._session(ws, token)
                finally:
                    self._ws = None
        except _HandlerFailed:
            raise
        except ConnectionClosed as exc:
            code = (
                exc.rcvd.code if exc.rcvd is not None else (exc.sent.code if exc.sent is not None else None)
            )
            reason = exc.rcvd.reason if exc.rcvd is not None else ""
            return _SessionEnd(
                close_code=code,
                detail=_close_detail(code, reason, exc),
                auth_failed=code == contract.WS_CLOSE_CODES["UNAUTHENTICATED"],
            )
        except InvalidStatus as exc:
            # Rule 12: the server answered the upgrade with HTTP (503 at capacity). Retryable, never "auth".
            status = exc.response.status_code
            return _SessionEnd(
                detail=f"upgrade refused: HTTP {status}",
                upgrade_status=status,
                retry_after=parse_retry_after(exc.response.headers.get(contract.H_RETRY_AFTER)),
            )
        except (TimeoutError, OSError, InvalidHandshake, InvalidURI) as exc:
            return _SessionEnd(detail=f"{type(exc).__name__}: {exc}")

    async def _session(self, ws: ClientConnection, token: str) -> _SessionEnd:
        loop = asyncio.get_running_loop()
        self._last_inbound = loop.time()
        self._rotate_requested = False
        hello = build_client_frame("hello", self._next_frame_id(), self._hello_payload(token))
        await ws.send(serialize(hello))
        try:
            reply = await asyncio.wait_for(self._await_reply(ws, hello.frame_id), self._handshake_timeout)
        except TimeoutError:
            return _SessionEnd(detail="handshake timed out")
        if reply.type == "error":
            code = str(reply.payload.get("code", ""))
            if code in ("UNAUTHENTICATED", "SESSION_REVOKED"):
                return _SessionEnd(
                    auth_failed=True, close_code=contract.WS_CLOSE_CODES["UNAUTHENTICATED"], detail=code
                )
            if code == "UNSUPPORTED_PROTOCOL_VERSION":
                raise RealtimeError(
                    f"server does not support realtime protocol version {contract.REALTIME_PROTOCOL_VERSION}",
                    code=code,
                )
            if code == "SUBSCRIPTION_LIMIT_EXCEEDED":
                # The application already holds its maximum number of concurrent connections; the server closes
                # 1001 (retryable) after this frame. ``retryAfterSeconds`` is a FLOOR for the reconnect, like a
                # refused upgrade's Retry-After (rule 12); the resume request is kept.
                hinted = reply.payload.get("retryAfterSeconds")
                retry_after = (
                    float(hinted)
                    if isinstance(hinted, (int, float)) and not isinstance(hinted, bool) and hinted > 0
                    else None
                )
                return _SessionEnd(
                    close_code=contract.WS_CLOSE_CODES["SERVER_SHUTDOWN"],
                    detail=f"handshake error {code}",
                    retry_after=retry_after,
                )
            return _SessionEnd(detail=f"handshake error {code}")

        await self._apply_welcome(reply.payload)
        for state in self._channels.values():
            state.granted = False
            state.denied = False
            state.revocations = 0
            state.awaiting_regrant = False
        self._set_state("connected")
        for start in range(0, len(self._channels), contract.DEFAULT_MAX_CHANNELS_PER_FRAME):
            batch = list(self._channels)[start : start + contract.DEFAULT_MAX_CHANNELS_PER_FRAME]
            await ws.send(
                serialize(build_client_frame("subscribe", self._next_frame_id(), {"channels": batch}))
            )

        heartbeat = asyncio.ensure_future(self._heartbeat(ws))
        rotation = asyncio.ensure_future(self._rotation(ws))
        try:
            while True:
                if self._stop.is_set():
                    await ws.close(code=contract.WS_CLOSE_CODES["CLIENT_CLOSED"], reason="client stop")
                try:
                    raw = await ws.recv()
                except ConnectionClosed as exc:
                    close_code = exc.rcvd.code if exc.rcvd is not None else None
                    reason = exc.rcvd.reason if exc.rcvd is not None else ""
                    return _SessionEnd(
                        welcomed=True,
                        rotate=self._rotate_requested,
                        close_code=close_code,
                        detail=_close_detail(close_code, reason, exc),
                        # Rule 13: the code decides, with or without a reason text (WebTransport may drop the
                        # SESSION_REVOKED frame and the reason; the 4401 alone still means "renew the token").
                        auth_failed=close_code == contract.WS_CLOSE_CODES["UNAUTHENTICATED"],
                    )
                self._last_inbound = loop.time()
                frame = parse_server_frame(raw)
                if frame is None:
                    logger.warning("evva_partner realtime: ignoring an unusable frame")
                    continue
                await self._dispatch(ws, frame)
        finally:
            pending = [heartbeat, rotation, *self._revoked_resubscribes.values()]
            self._revoked_resubscribes.clear()
            for task in pending:
                task.cancel()
            for task in pending:
                with contextlib.suppress(asyncio.CancelledError, Exception):
                    await task

    def _hello_payload(self, token: str) -> dict[str, Any]:
        # asyncapi HelloPayload: the application branch is chosen by `principal`, never by the token's
        # shape.
        payload: dict[str, Any] = {
            contract.HELLO_CREDENTIAL: token,
            contract.HELLO_PRINCIPAL: contract.PRINCIPAL_APPLICATION,
        }
        self._resumed_by_cursor = set()
        if self.resume_token is not None:
            cursors: list[dict[str, Any]] = []
            for channel, state in self._channels.items():
                if not state.held_before or len(cursors) >= contract.DEFAULT_MAX_RESUME_CURSORS:
                    continue
                entry: dict[str, Any] = {"channel": channel, "seq": state.acked or contract.SEQ_NONE}
                if state.cursor is not None:
                    # Rule 11 (asyncapi ResumeRequest.cursors[].cursor, 1.3.0): replay from the journal after
                    # it.
                    entry[contract.RESUME_FEED_CURSOR] = state.cursor
                    self._resumed_by_cursor.add(channel)
                cursors.append(entry)
            payload[contract.HELLO_RESUME] = {
                "token": self.resume_token,
                "cursors": cursors,
                "supersede": True,
            }
        return payload

    async def _await_reply(self, ws: ClientConnection, frame_id: str) -> Frame:
        while True:
            frame = parse_server_frame(await ws.recv())
            if frame is not None and frame.frame_id == frame_id and frame.type in ("welcome", "error"):
                return frame

    async def _apply_welcome(self, payload: dict[str, Any]) -> None:
        ref = payload.get("connectionRef")
        had_token = self.resume_token is not None
        self.resume_token = ref if isinstance(ref, str) and ref else None
        resume = payload.get("resume")
        resume = resume if isinstance(resume, dict) else {}
        attempted = bool(resume.get("attempted"))
        accepted = attempted and bool(resume.get("ok"))
        if not accepted:
            # A refused (or unasked) resume replays nothing and keeps no position: drop every mark, so a
            # restarted stream's frames are not discarded as duplicates, and catch up from the record — EXCEPT
            # a channel resumed by its feed cursor (rule 11): the server replays it from that cursor whatever
            # the token's fate, continuing at seq + 1; a refusal of the cursor arrives as RESUME_REJECTED for
            # it.
            # Except a `malformed` resume: the server refused to parse it before it stashed any cursor,
            # so nothing is replayed — every channel owes a catch-up.
            malformed = resume.get("reason") == "malformed"
            by_cursor = self._resumed_by_cursor if attempted and not malformed else set()
            for channel, state in self._channels.items():
                if channel not in by_cursor:
                    state.acked = None
            if (
                all(channel in by_cursor for channel, s in self._channels.items() if s.held_before)
                and by_cursor
            ):
                return
            reason = RESYNC_RESUME_REFUSED if (attempted and had_token) else RESYNC_NO_RESUME
            detail = str(resume.get("reason", "")) if attempted else ""
            await _call(self._on_resync, Resync(reason, None, detail))
            return
        # The server's welcome.resume: {attempted, ok, reason?, channels?}.
        # `channels` lists what its record covered; a held channel missing from it owes a re-read, exactly as
        # the browser client treats it. A server predating the list sends none and nothing is inferred.
        vouched = resume.get("channels")
        if isinstance(vouched, list):
            named = {c for c in vouched if isinstance(c, str)}
            for channel, state in self._channels.items():
                # A sourced channel resumed by cursor is never vouched (rule 11): not a hole.
                if state.held_before and channel not in named and channel not in self._resumed_by_cursor:
                    state.acked = None
                    await _call(self._on_resync, Resync(RESYNC_RESUME_UNVOUCHED, channel))

    # ── frames ─────────────────────────────────────────────────────────────────────────────────────

    async def _dispatch(self, ws: ClientConnection, frame: Frame) -> None:
        if frame.type == "subscribed":
            for channel in frame.payload.get("granted", []) or []:
                if isinstance(channel, str) and channel in self._channels:
                    state = self._channels[channel]
                    state.granted = True
                    state.held_before = True
                    if state.awaiting_regrant:
                        state.awaiting_regrant = False
                        await _call(self._on_resync, Resync(RESYNC_SUBSCRIPTION_RESTORED, channel))
            denied_now = False
            for channel in frame.payload.get("denied", []) or []:
                if isinstance(channel, str) and channel in self._channels:
                    state = self._channels[channel]
                    state.granted = False
                    state.denied = True
                    state.awaiting_regrant = False
                    state.acked = None
                    state.cursor = None
                    denied_now = True
                    logger.warning("evva_partner realtime: subscription denied for %s", channel)
                    await _call(self._on_resync, Resync(RESYNC_SUBSCRIPTION_DENIED, channel))
            if denied_now and all(state.denied for state in self._channels.values()):
                # The same in every SDK: nothing can be held — stop instead of idling
                # connected or reconnecting into the same denial; the durable feed carries on.
                raise RealtimeError(
                    "every realtime channel was denied; continue on the durable feed",
                    code="SUBSCRIPTION_DENIED",
                )
            return
        if frame.type == "event":
            await self._deliver(ws, frame)
            return
        if frame.type == "error":
            code = str(frame.payload.get("code", ""))
            detail = str(frame.payload.get("detail", ""))
            if code == "RESUME_REJECTED":
                # The server names the channel in the envelope; older servers only in the detail text.
                channel = frame.channel or self._channel_from_detail(detail)
                if channel is not None and channel in self._channels:
                    self._channels[channel].acked = None
                    # The server refused the cursor (invalid, expired, too far behind): the feed takes over.
                    self._channels[channel].cursor = None
                await _call(self._on_resync, Resync(RESYNC_RESUME_REJECTED, channel, detail))
                return
            if code == "SUBSCRIPTION_REVOKED":
                await self._on_subscription_revoked(
                    ws, frame.channel or self._channel_from_detail(detail), detail
                )
                return
            logger.warning("evva_partner realtime: server error %s: %s", code, detail)
            return
        # pong / unsubscribed: liveness only (already recorded).

    async def _on_subscription_revoked(self, ws: ClientConnection, channel: str | None, detail: str) -> None:
        """The server dropped a held channel (see rule 9 of the module docstring)."""
        if channel is None or channel not in self._channels:
            return  # not ours to act on
        state = self._channels[channel]
        state.granted = False
        state.acked = None  # the server's position for it is gone
        state.cursor = None
        state.revocations += 1
        state.awaiting_regrant = True
        logger.warning(
            "evva_partner realtime: channel %s revoked by the server; resync from the feed", channel
        )
        await _call(self._on_resync, Resync(RESYNC_SUBSCRIPTION_REVOKED, channel, detail))
        delay = min(30.0, 1.0 * 2 ** min(state.revocations - 1, 5))
        previous = self._revoked_resubscribes.pop(channel, None)
        if previous is not None:
            previous.cancel()
        self._revoked_resubscribes[channel] = asyncio.ensure_future(
            self._resubscribe_revoked(ws, channel, delay)
        )

    async def _resubscribe_revoked(self, ws: ClientConnection, channel: str, delay: float) -> None:
        await asyncio.sleep(delay)
        self._revoked_resubscribes.pop(channel, None)
        state = self._channels.get(channel)
        if self._stop.is_set() or state is None or state.granted or state.denied:
            return
        with contextlib.suppress(ConnectionClosed):
            await ws.send(
                serialize(build_client_frame("subscribe", self._next_frame_id(), {"channels": [channel]}))
            )

    def _channel_from_detail(self, detail: str) -> str | None:
        for channel in self._channels:
            if f"'{channel}'" in detail:
                return channel
        return None

    async def _deliver(self, ws: ClientConnection, frame: Frame) -> None:
        channel = frame.channel
        if channel is None or channel not in self._channels:
            return
        state = self._channels[channel]
        seq = frame.seq
        # The browser client's rule (SEQ_FIRST): seq 1 after a higher mark is a stream
        # restart (a lost Redis counter), not a duplicate — re-deliver and ask for a resync rather than drop
        # the whole restarted stream as duplicates. A smaller seq is a replay overlap and is skipped.
        if seq is not None and state.acked is not None:
            if seq == contract.SEQ_FIRST and state.acked >= contract.SEQ_FIRST:
                state.acked = None
                await _call(self._on_resync, Resync(RESYNC_STREAM_RESTART, channel))
            elif seq <= state.acked:
                return  # a duplicate (replay overlap); already handled and acked
            elif seq > state.acked + 1:
                await _call(
                    self._on_resync, Resync(RESYNC_GAP, channel, f"expected {state.acked + 1}, got {seq}")
                )
        event = RealtimeEvent(
            channel=channel,
            seq=seq,
            payload=frame.payload,
            frame_id=frame.frame_id,
            correlation_id=frame.correlation_id,
        )
        self._handling = True
        try:
            await _call(self._handler, event)
        except Exception as exc:
            raise _HandlerFailed(exc) from exc
        finally:
            self._handling = False
        if seq is not None:
            state.acked = seq
            cursor = frame.payload.get(contract.EV_CURSOR)
            # An event without a usable cursor leaves no resumable position: forget the older one rather than
            # resume from it (which would replay this very event under a new seq).
            valid = isinstance(cursor, str) and contract.RESUME_CURSOR_PATTERN.match(cursor) is not None
            state.cursor = cursor if valid else None
            ack = build_client_frame("ack", self._next_frame_id(), {}, channel=channel, seq=seq)
            with contextlib.suppress(ConnectionClosed):
                await ws.send(serialize(ack))

    # ── background tasks ───────────────────────────────────────────────────────────────────────────

    async def _heartbeat(self, ws: ClientConnection) -> None:
        loop = asyncio.get_running_loop()
        while True:
            await asyncio.sleep(self._heartbeat_interval)
            if loop.time() - self._last_inbound > self._heartbeat_interval + self._heartbeat_grace:
                logger.warning("evva_partner realtime: connection silent; replacing it")
                await ws.close(code=contract.WS_CLOSE_CODES["CLIENT_CLOSED"], reason="heartbeat timeout")
                return
            with contextlib.suppress(ConnectionClosed):
                await ws.send(serialize(build_client_frame("ping", self._next_frame_id(), {})))

    async def _rotation(self, ws: ClientConnection) -> None:
        # asyncapi: "The token's expiry closes it UNAUTHENTICATED at that instant". So the client
        # replaces the connection `token_rotation_margin` before expiry, with a fresh token, instead of losing
        # it.
        expires_in = self._tokens.expires_in()
        horizon = self._lifetime - self._rotation_margin
        if expires_in is not None:
            horizon = min(horizon, expires_in - self._rotation_margin)
        await asyncio.sleep(max(horizon, 1.0))
        logger.info("evva_partner realtime: rotating the connection before the credential expires")
        self._rotate_requested = True
        await ws.close(code=contract.WS_CLOSE_CODES["CLIENT_CLOSED"], reason="credential rotation")


def _close_detail(code: int | None, reason: str, exc: BaseException) -> str:
    """A readable detail for a close, with or without a reason text (rule 13)."""
    if reason:
        return reason
    return f"closed {code} without a reason" if code is not None else f"{type(exc).__name__} (no close frame)"


def application_client(
    *,
    tokens: TokenSource,
    url: str,
    application_id: str,
    handler: RealtimeHandler,
    on_resync: ResyncHandler | None = None,
    **options: Any,
) -> RealtimeClient:
    """A :class:`RealtimeClient` subscribed to the application's own channel."""
    return RealtimeClient(
        tokens=tokens,
        url=url,
        channels=[contract.application_channel(application_id)],
        handler=handler,
        on_resync=on_resync,
        **options,
    )
