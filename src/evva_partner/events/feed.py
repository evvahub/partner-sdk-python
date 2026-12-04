"""Durable feed consumer: ``GET /partner/v1/events?after=<cursor>&limit=`` in a loop.

Semantics — at-least-once, stated precisely:

* the checkpoint is saved only AFTER the handler for an event has returned, so a crash between the two
  re-delivers that event on restart; nothing is ever checkpointed past an event whose handler failed;
* a :class:`~evva_partner.events.stores.DedupStore` suppresses repeats (``seen`` is checked before the
  handler, ``remember`` is called after it succeeded — never before, or a failed handler would be skipped);
* a handler exception stops the consumer and propagates; the checkpoint stays at the last success;
* ``410 CURSOR_EXPIRED`` (cursor older than retention) calls ``on_cursor_expired(error, cursor)``: re-read the
  state you depend on over REST, then return the cursor to continue from (``None`` = oldest retained);
* :meth:`FeedConsumer.stop` is graceful: the in-flight handler finishes, its checkpoint is saved, ``run``
  returns. Transient failures (network, 5xx, 429 — after the client's own retries) back off and continue.
"""

from __future__ import annotations

import asyncio
import contextlib
import inspect
import logging
import random
import signal
import threading
from collections.abc import Awaitable, Callable, Iterable
from typing import TYPE_CHECKING, Any, TypeVar, cast

from ..errors import CursorExpiredError, NetworkError, RateLimitedError, ServerError
from ..retry import RetryPolicy
from .model import Event, parse_event
from .stores import DEFAULT_DEDUP_TTL_SECONDS, AnyCheckpointStore, AnyDedupStore, CheckpointStore, DedupStore

if TYPE_CHECKING:
    from ..async_client import AsyncEvvaPartnerClient
    from ..client import EvvaPartnerClient

logger = logging.getLogger("evva_partner.feed")

T = TypeVar("T")

Handler = Callable[[Event], None]
AsyncHandler = Callable[[Event], Awaitable[None] | None]
ResyncCallback = Callable[[CursorExpiredError, str | None], str | None]
AsyncResyncCallback = Callable[[CursorExpiredError, str | None], Awaitable[str | None] | str | None]

_TRANSIENT = (NetworkError, ServerError, RateLimitedError)
#: Backoff between failed polls: full jitter, 1 s doubling to 60 s.
_POLL_BACKOFF = RetryPolicy(max_attempts=1_000_000, base_delay=1.0, max_delay=60.0)


async def _maybe_await(value: Awaitable[T] | T) -> T:
    if inspect.isawaitable(value):
        return await cast("Awaitable[T]", value)
    return value


class _FeedState:
    def __init__(
        self,
        *,
        consumer_id: str,
        batch_size: int,
        poll_interval: float,
        dedup_ttl_seconds: float,
        start_after: str | None,
        checkpoint_every: int,
    ) -> None:
        if not consumer_id:
            raise ValueError("consumer_id is required (it keys the checkpoint)")
        if batch_size < 1:
            raise ValueError("batch_size must be >= 1")
        if checkpoint_every < 1:
            raise ValueError("checkpoint_every must be >= 1")
        self.consumer_id = consumer_id
        self.batch_size = batch_size
        self.poll_interval = poll_interval
        self.dedup_ttl = dedup_ttl_seconds
        self.start_after = start_after
        self.checkpoint_every = checkpoint_every
        self.cursor: str | None = None
        self.handled = 0
        self.skipped_duplicates = 0
        self._failures = 0
        self._rng = random.Random()

    def next_backoff(self, error: Exception) -> float:
        self._failures += 1
        retry_after = getattr(error, "retry_after", None)
        if isinstance(retry_after, (int, float)) and retry_after > 0:
            return float(retry_after)
        return _POLL_BACKOFF.backoff(self._failures, self._rng)

    def ok(self) -> None:
        self._failures = 0


class FeedConsumer(_FeedState):
    """Synchronous durable feed consumer. Run it in its own thread or process."""

    def __init__(
        self,
        client: EvvaPartnerClient,
        *,
        consumer_id: str,
        handler: Handler,
        checkpoints: CheckpointStore,
        dedup: DedupStore | None = None,
        on_cursor_expired: ResyncCallback | None = None,
        batch_size: int = 100,
        poll_interval: float = 2.0,
        dedup_ttl_seconds: float = DEFAULT_DEDUP_TTL_SECONDS,
        start_after: str | None = None,
        checkpoint_every: int = 1,
    ) -> None:
        super().__init__(
            consumer_id=consumer_id,
            batch_size=batch_size,
            poll_interval=poll_interval,
            dedup_ttl_seconds=dedup_ttl_seconds,
            start_after=start_after,
            checkpoint_every=checkpoint_every,
        )
        self._client = client
        self._handler = handler
        self._checkpoints = checkpoints
        self._dedup = dedup
        self._on_expired = on_cursor_expired
        self._stop = threading.Event()

    def stop(self) -> None:
        """Ask the consumer to stop after the in-flight handler; ``run`` then saves and returns."""
        self._stop.set()

    @property
    def stopping(self) -> bool:
        return self._stop.is_set()

    def run(self, *, stop_when_idle: bool = False) -> None:
        """Consume until :meth:`stop` (or, with ``stop_when_idle``, until the feed has nothing new)."""
        # openapi listEvents: no `after` (no checkpoint, no start_after) starts at the OLDEST retained event.
        self.cursor = self._checkpoints.load(self.consumer_id) or self.start_after
        while not self._stop.is_set():
            try:
                fetched = self.poll_once()
            except CursorExpiredError as exc:
                self._resync(exc)
                continue
            except _TRANSIENT as exc:
                delay = self.next_backoff(exc)
                logger.warning(
                    "evva_partner feed: poll failed (%s); retrying in %.1fs", type(exc).__name__, delay
                )
                self._stop.wait(delay)
                continue
            if fetched == 0:
                if stop_when_idle:
                    return
                self._stop.wait(self.poll_interval)

    def poll_once(self) -> int:
        """Fetch one page after the current cursor and handle it. Returns how many events it contained."""
        page = self._client.events.list(after=self.cursor, limit=self.batch_size)
        self.ok()
        pending = 0
        completed = True
        for raw in page.items:
            if self._stop.is_set():
                completed = False
                break
            event = parse_event(raw)
            if self._dedup is not None and self._dedup.seen(event.event_id):
                self.skipped_duplicates += 1
            else:
                self._handler(event)
                if self._dedup is not None:
                    self._dedup.remember(event.event_id, self.dedup_ttl)
                self.handled += 1
            # Decision: an event's own `cursor` is the position AFTER it, so it is checkpointed once its
            # handler returned; an event without one is covered by the page's nextCursor below.
            if event.cursor:
                self.cursor = event.cursor
                pending += 1
                if pending >= self.checkpoint_every:
                    self._checkpoints.save(self.consumer_id, self.cursor)
                    pending = 0
        if completed and page.next_cursor and page.next_cursor != self.cursor:
            self.cursor = page.next_cursor
            pending += 1
        if pending and self.cursor is not None:
            self._checkpoints.save(self.consumer_id, self.cursor)
        return len(page.items)

    def _resync(self, exc: CursorExpiredError) -> None:
        if self._on_expired is None:
            raise exc
        logger.warning("evva_partner feed: cursor expired; resyncing")
        self.cursor = self._on_expired(exc, self.cursor)
        if self.cursor is not None:
            self._checkpoints.save(self.consumer_id, self.cursor)


class AsyncFeedConsumer(_FeedState):
    """Asyncio durable feed consumer. Handlers and stores may be sync or async.

    Cancelling the task that runs :meth:`run` is also graceful: an in-flight handler is allowed to finish and
    its checkpoint is saved before the cancellation propagates.
    """

    def __init__(
        self,
        client: AsyncEvvaPartnerClient,
        *,
        consumer_id: str,
        handler: AsyncHandler,
        checkpoints: AnyCheckpointStore,
        dedup: AnyDedupStore | None = None,
        on_cursor_expired: AsyncResyncCallback | None = None,
        batch_size: int = 100,
        poll_interval: float = 2.0,
        dedup_ttl_seconds: float = DEFAULT_DEDUP_TTL_SECONDS,
        start_after: str | None = None,
        checkpoint_every: int = 1,
    ) -> None:
        super().__init__(
            consumer_id=consumer_id,
            batch_size=batch_size,
            poll_interval=poll_interval,
            dedup_ttl_seconds=dedup_ttl_seconds,
            start_after=start_after,
            checkpoint_every=checkpoint_every,
        )
        self._client = client
        self._handler = handler
        self._checkpoints = checkpoints
        self._dedup = dedup
        self._on_expired = on_cursor_expired
        self._stop = asyncio.Event()
        self._wake = asyncio.Event()
        self._loaded = False

    def stop(self) -> None:
        self._stop.set()
        self._wake.set()

    def wake(self) -> None:
        """Poll now instead of waiting out ``poll_interval`` (used by the realtime fallback)."""
        self._wake.set()

    @property
    def stopping(self) -> bool:
        return self._stop.is_set()

    async def _sleep(self, seconds: float) -> None:
        with contextlib.suppress(asyncio.TimeoutError):
            await asyncio.wait_for(self._wake.wait(), timeout=seconds)

    async def load(self) -> None:
        if not self._loaded:
            self.cursor = await _maybe_await(self._checkpoints.load(self.consumer_id)) or self.start_after
            self._loaded = True

    async def run(self, *, stop_when_idle: bool = False) -> None:
        await self.load()
        while not self._stop.is_set():
            # Cleared BEFORE the poll, so a wake() that arrives while polling is not lost.
            self._wake.clear()
            try:
                fetched = await self.poll_once()
            except CursorExpiredError as exc:
                await self._resync(exc)
                continue
            except _TRANSIENT as exc:
                delay = self.next_backoff(exc)
                logger.warning(
                    "evva_partner feed: poll failed (%s); retrying in %.1fs", type(exc).__name__, delay
                )
                await self._sleep(delay)
                continue
            if fetched == 0:
                if stop_when_idle:
                    return
                await self._sleep(self.poll_interval)

    async def poll_once(self) -> int:
        await self.load()
        page = await self._client.events.list(after=self.cursor, limit=self.batch_size)
        self.ok()
        pending = 0
        completed = True
        for raw in page.items:
            if self._stop.is_set():
                completed = False
                break
            event = parse_event(raw)
            if self._dedup is not None and await _maybe_await(self._dedup.seen(event.event_id)):
                self.skipped_duplicates += 1
            else:
                await self._handle_shielded(event)
            if event.cursor:
                self.cursor = event.cursor
                pending += 1
                if pending >= self.checkpoint_every:
                    await self._save()
                    pending = 0
        if completed and page.next_cursor and page.next_cursor != self.cursor:
            self.cursor = page.next_cursor
            pending += 1
        if pending:
            await self._save()
        return len(page.items)

    async def _handle(self, event: Event) -> None:
        await _maybe_await(self._handler(event))
        if self._dedup is not None:
            await _maybe_await(self._dedup.remember(event.event_id, self.dedup_ttl))
        self.handled += 1

    async def _handle_shielded(self, event: Event) -> None:
        task = asyncio.ensure_future(self._handle(event))
        try:
            await asyncio.shield(task)
        except asyncio.CancelledError:
            # Graceful cancellation: the handler already started, so let it finish and record its position.
            self._stop.set()
            try:
                await task
            finally:
                if task.done() and not task.cancelled() and task.exception() is None and event.cursor:
                    self.cursor = event.cursor
                    await self._save()
            raise

    async def _save(self) -> None:
        if self.cursor is not None:
            await _maybe_await(self._checkpoints.save(self.consumer_id, self.cursor))

    async def _resync(self, exc: CursorExpiredError) -> None:
        if self._on_expired is None:
            raise exc
        logger.warning("evva_partner feed: cursor expired; resyncing")
        self.cursor = await _maybe_await(self._on_expired(exc, self.cursor))
        await self._save()


def stop_on_signals(
    consumer: FeedConsumer | AsyncFeedConsumer,
    signals: Iterable[signal.Signals] = (signal.SIGINT, signal.SIGTERM),
) -> None:
    """Install handlers that stop ``consumer`` gracefully (main thread only; for the async consumer, call
    it from inside the running loop)."""
    if isinstance(consumer, AsyncFeedConsumer):
        loop = asyncio.get_running_loop()
        for sig in signals:
            loop.add_signal_handler(sig, consumer.stop)
        return

    def _handler(signum: int, frame: Any) -> None:
        consumer.stop()

    for sig in signals:
        signal.signal(sig, _handler)
