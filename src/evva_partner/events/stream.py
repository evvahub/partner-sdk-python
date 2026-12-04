"""Realtime + durable feed as one stream: low latency from the WebSocket, completeness from the feed.

    stream = PartnerEventStream(client, consumer_id="crm-sync", handler=on_event,
                                checkpoints=store, dedup=store)
    await stream.run()

How the two cooperate (and why it is safe):

* every event reaches ``handler`` through ONE gate that checks the dedup store, calls the handler and only
  then remembers the event id — serialised by a lock, so the same event arriving over realtime and from
  the feed at the same moment is handled once;
* only the FEED advances the durable checkpoint. A realtime frame never moves it: realtime may drop frames
  beyond its short resume window, and a checkpoint taken from it could skip what was dropped;
* the feed polls every ``feed_poll_interval`` (60 s) while realtime is healthy and immediately whenever
  realtime reports a possible hole (refused resume, ``RESUME_REJECTED``, gap, denied subscription, reconnect
  without resume) — "fall back to the durable feed from the last checkpoint";
* if a handler fails on a realtime delivery, the event is not remembered and the feed redelivers it; a failure
  on the feed path stops the stream (at-least-once, checkpoint at the last success);
* if realtime fails fatally (e.g. authentication refused repeatedly), the stream keeps running on the feed
  alone at ``fallback_poll_interval``.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, Any

from .. import contract
from ..errors import RealtimeError
from ..models import application_id_of
from ..realtime.client import RealtimeClient, RealtimeEvent, Resync
from .feed import AsyncFeedConsumer, AsyncHandler, AsyncResyncCallback, _maybe_await
from .model import Event
from .stores import DEFAULT_DEDUP_TTL_SECONDS, AnyCheckpointStore, AnyDedupStore

if TYPE_CHECKING:
    from ..async_client import AsyncEvvaPartnerClient

logger = logging.getLogger("evva_partner.stream")


class PartnerEventStream:
    def __init__(
        self,
        client: AsyncEvvaPartnerClient,
        *,
        consumer_id: str,
        handler: AsyncHandler,
        checkpoints: AnyCheckpointStore,
        dedup: AnyDedupStore,
        application_id: str | None = None,
        channels: Sequence[str] | None = None,
        on_cursor_expired: AsyncResyncCallback | None = None,
        feed_poll_interval: float = 60.0,  # periodic catch-up while realtime is healthy (as the TS SDK)
        fallback_poll_interval: float = 2.0,
        batch_size: int = 100,
        dedup_ttl_seconds: float = DEFAULT_DEDUP_TTL_SECONDS,
        realtime_options: Mapping[str, Any] | None = None,
    ) -> None:
        self._client = client
        self._handler = handler
        self._dedup = dedup
        self._dedup_ttl = dedup_ttl_seconds
        self._application_id = application_id
        self._channels = list(channels) if channels else None
        self._fallback_poll_interval = fallback_poll_interval
        self._realtime_options = dict(realtime_options or {})
        self._gate = asyncio.Lock()
        self.feed = AsyncFeedConsumer(
            client,
            consumer_id=consumer_id,
            handler=self._from_feed,
            checkpoints=checkpoints,
            dedup=None,  # the gate below deduplicates both paths
            on_cursor_expired=on_cursor_expired,
            batch_size=batch_size,
            poll_interval=feed_poll_interval,
        )
        self.realtime: RealtimeClient | None = None
        self.realtime_failure: BaseException | None = None
        self.handled_realtime = 0
        self.handled_feed = 0

    async def _handle_once(self, event: Event) -> bool:
        async with self._gate:
            if await _maybe_await(self._dedup.seen(event.event_id)):
                return False
            await _maybe_await(self._handler(event))
            await _maybe_await(self._dedup.remember(event.event_id, self._dedup_ttl))
            return True

    async def _from_feed(self, event: Event) -> None:
        if await self._handle_once(event):
            self.handled_feed += 1

    async def _from_realtime(self, frame: RealtimeEvent) -> None:
        # asyncapi `partnerApplication`: the application channel carries the event envelope v1, byte-
        #   compatible with /events. A payload that is not one is treated as a hint to poll the feed now.
        event = frame.event
        if event is None:
            # Not an envelope (e.g. a content-free invalidation signal): the record is in the feed.
            self.feed.wake()
            return
        try:
            if await self._handle_once(event):
                self.handled_realtime += 1
        except Exception:
            logger.exception(
                "evva_partner stream: handler failed on a realtime delivery; the feed will retry it"
            )
            self.feed.wake()

    def _on_resync(self, resync: Resync) -> None:
        logger.info(
            "evva_partner stream: catching up from the feed (%s %s)", resync.reason, resync.channel or ""
        )
        self.feed.wake()

    def stop(self) -> None:
        self.feed.stop()
        if self.realtime is not None:
            self.realtime.stop()

    async def _resolve_channels(self) -> list[str]:
        if self._channels:
            return self._channels
        application_id = self._application_id
        if application_id is None:
            application_id = application_id_of(await self._client.app.me())
            if application_id is None:
                raise RealtimeError("app.me() returned no application.id; pass application_id= or channels=")
        return [contract.application_channel(application_id)]

    async def run(self) -> None:
        """Run until :meth:`stop`, a feed-path handler failure, or a fatal feed error."""
        self.realtime = RealtimeClient(
            tokens=self._client.tokens,
            url=self._client.realtime_url,
            channels=await self._resolve_channels(),
            handler=self._from_realtime,
            on_resync=self._on_resync,
            user_agent=self._client.user_agent,
            **self._realtime_options,
        )
        feed_task = asyncio.ensure_future(self.feed.run())
        realtime_task = asyncio.ensure_future(self.realtime.run())
        try:
            done, _ = await asyncio.wait({feed_task, realtime_task}, return_when=asyncio.FIRST_COMPLETED)
            if realtime_task in done and not feed_task.done():
                failure = realtime_task.exception()
                if failure is not None and not isinstance(failure, RealtimeError):
                    raise failure
                if failure is not None:
                    self.realtime_failure = failure
                    logger.error(
                        "evva_partner stream: realtime stopped (%s); continuing on the feed alone", failure
                    )
                    self.feed.poll_interval = self._fallback_poll_interval
                    self.feed.wake()
                await feed_task
            else:
                await feed_task  # re-raises a feed failure
        finally:
            self.stop()
            for task in (feed_task, realtime_task):
                if not task.done():
                    with contextlib.suppress(asyncio.CancelledError, Exception):
                        await asyncio.wait_for(asyncio.shield(task), timeout=10.0)
                    task.cancel()
