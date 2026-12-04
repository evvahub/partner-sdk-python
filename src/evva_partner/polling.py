"""Polling with backoff — the FALLBACK for statuses that have no event.

Prefer the durable feed, realtime or webhooks wherever an event exists. Wait ``i`` (1-based) is full jitter
``random * min(max_delay, initial_delay * factor ** (i - 1))``, never under ``min_delay`` (no tight loop), and
never past ``max_wait`` in total (:class:`PollTimeoutError`). A 429 or 503 the HTTP client gave up on is not
fatal: the poll waits at least its ``Retry-After`` and asks again; every other error ends the poll. The same
contract in all four SDKs (TypeScript ``waitFor``, Go ``WaitFor``, PHP). Cancel the async variant by
cancelling its task (or ``asyncio.timeout``); bound the sync one with ``max_wait``.

Typed wrappers (``client.waits`` / ``await client.waits``) for the statuses the platform journals NO
event for (asyncapi ``IntegrationEventType``: "media ready/failed (upload finalisation writes no outbox fact;
poll getMediaProcessingStatus), AI job completed/failed (MODULE ai writes none), content scheduled"):

* ``media_processing`` — ``getMediaAssetStatuses`` until every asked asset is ``ready`` / ``failed`` /
  ``unavailable`` (:data:`MEDIA_TERMINAL_STATES`);
* ``ai_studio_image`` — ``getAiStudioImage`` until ``generation.state`` is terminal
  (:data:`AI_GENERATION_TERMINAL_STATES`, server ``TERMINAL_GENERATION_STATES``); * ``ai_workflow_run`` —
  ``getAiWorkflowRun`` until ``run.state`` is terminal (``TERMINAL_WORKFLOW_RUN_STATES``);
  the read also ADVANCES the run (the server's own poll contract); * ``ai_automation_run`` —
  ``getAiAutomationRun`` until ``run.state`` is terminal (``AUTOMATION_RUN_STATES`` without
  successors);
* ``scheduled_content`` — ``getContent`` until the post left its scheduled DRAFT (:func:`content_settled`).

Each returns the last answer (the terminal one); none raises on a FAILED / REFUSED outcome — read the state.
"""

from __future__ import annotations

import asyncio
import random as _random
import time
from collections.abc import Awaitable, Callable, Mapping, Sequence
from typing import Any, Generic, TypeVar

from .errors import ApiError, EvvaError, RateLimitedError

T = TypeVar("T")

DEFAULT_INITIAL_DELAY = 1.0
DEFAULT_FACTOR = 2.0
DEFAULT_MAX_DELAY = 30.0
DEFAULT_MIN_DELAY = 0.5
DEFAULT_MAX_WAIT = 600.0


class PollTimeoutError(EvvaError, Generic[T]):
    """The status did not become terminal within ``max_wait``; ``last_value`` is what the last poll
    answered."""

    def __init__(self, waited: float, last_value: T | None) -> None:
        super().__init__(f"the status did not become terminal within {waited:.1f} s")
        self.last_value = last_value


def poll_delay(
    attempt: int,
    *,
    initial_delay: float = DEFAULT_INITIAL_DELAY,
    factor: float = DEFAULT_FACTOR,
    max_delay: float = DEFAULT_MAX_DELAY,
    min_delay: float = DEFAULT_MIN_DELAY,
    retry_after: float | None = None,
    random: Callable[[], float] = _random.random,
) -> float:
    """Seconds before poll ``attempt + 1``: full jitter under the ceiling, the floor, and the Retry-After
    floor."""
    ceiling = min(max_delay, initial_delay * factor ** max(0, attempt - 1))
    delay = max(min(min_delay, max_delay), random() * ceiling)
    return delay if retry_after is None else max(delay, retry_after)


def _overloaded(error: ApiError) -> bool:
    """A 429 or a 503 the HTTP client gave up on: wait (at least its Retry-After) and ask again."""
    return isinstance(error, RateLimitedError) or error.status == 503


def wait_for(
    fetch: Callable[[], T],
    *,
    until: Callable[[T], bool],
    initial_delay: float = DEFAULT_INITIAL_DELAY,
    factor: float = DEFAULT_FACTOR,
    max_delay: float = DEFAULT_MAX_DELAY,
    min_delay: float = DEFAULT_MIN_DELAY,
    max_wait: float = DEFAULT_MAX_WAIT,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
    random: Callable[[], float] = _random.random,
) -> T:
    """Poll ``fetch`` until ``until(value)``; returns that value (see the module docstring)."""
    started, attempt = clock(), 0
    last: T | None = None
    while True:
        attempt += 1
        retry_after: float | None = None
        try:
            last = fetch()
            if until(last):
                return last
        except ApiError as exc:
            if not _overloaded(exc):
                raise
            retry_after = exc.retry_after
        delay = poll_delay(
            attempt,
            initial_delay=initial_delay,
            factor=factor,
            max_delay=max_delay,
            min_delay=min_delay,
            retry_after=retry_after,
            random=random,
        )
        waited = clock() - started
        if waited + delay > max_wait:
            raise PollTimeoutError(waited, last)
        sleep(delay)


async def async_wait_for(
    fetch: Callable[[], Awaitable[T]],
    *,
    until: Callable[[T], bool],
    initial_delay: float = DEFAULT_INITIAL_DELAY,
    factor: float = DEFAULT_FACTOR,
    max_delay: float = DEFAULT_MAX_DELAY,
    min_delay: float = DEFAULT_MIN_DELAY,
    max_wait: float = DEFAULT_MAX_WAIT,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    clock: Callable[[], float] = time.monotonic,
    random: Callable[[], float] = _random.random,
) -> T:
    """The asyncio twin of :func:`wait_for`; cancel its task to stop it."""
    started, attempt = clock(), 0
    last: T | None = None
    while True:
        attempt += 1
        retry_after: float | None = None
        try:
            last = await fetch()
            if until(last):
                return last
        except ApiError as exc:
            if not _overloaded(exc):
                raise
            retry_after = exc.retry_after
        delay = poll_delay(
            attempt,
            initial_delay=initial_delay,
            factor=factor,
            max_delay=max_delay,
            min_delay=min_delay,
            retry_after=retry_after,
            random=random,
        )
        waited = clock() - started
        if waited + delay > max_wait:
            raise PollTimeoutError(waited, last)
        await sleep(delay)


# ── typed wrappers: what "done" means for each status without an event ──────────────────────────────────

#: ``getMediaAssetStatuses`` ``state`` words that end a wait (``processing`` does not). ``unavailable`` = not
#: this creator's asset, or gone — the server's no-existence-oracle answer.
MEDIA_TERMINAL_STATES: frozenset[str] = frozenset({"ready", "failed", "unavailable"})
#: The server's terminal AI generation states.
AI_GENERATION_TERMINAL_STATES: frozenset[str] = frozenset({"SUCCEEDED", "FAILED", "CANCELLED", "REFUSED"})
#: The server's terminal AI workflow-run states.
AI_WORKFLOW_RUN_TERMINAL_STATES: frozenset[str] = frozenset({"SUCCEEDED", "FAILED", "CANCELLED", "REFUSED"})
#: The server's AI automation-run states that have no successor.
AI_AUTOMATION_RUN_TERMINAL_STATES: frozenset[str] = frozenset({"SUCCEEDED", "FAILED", "CANCELLED"})


def media_ids_param(media_asset_ids: str | Sequence[str]) -> tuple[list[str], str]:
    """The asked ids and the comma-separated ``ids`` query value (``getMediaAssetStatuses``)."""
    ids = [media_asset_ids] if isinstance(media_asset_ids, str) else list(media_asset_ids)
    if not ids or not all(isinstance(i, str) and i and "," not in i for i in ids):
        raise ValueError("media_asset_ids must be one or more non-empty asset ids")
    return ids, ",".join(ids)


def media_settled(answer: Mapping[str, Any], ids: Sequence[str]) -> bool:
    """Every asked asset has a terminal state in a ``MediaAssetStatuses`` answer."""
    assets = answer.get("assets")
    states = {
        item.get("mediaAssetId"): item.get("state")
        for item in (assets if isinstance(assets, list) else [])
        if isinstance(item, Mapping)
    }
    return all(states.get(i) in MEDIA_TERMINAL_STATES for i in ids)


def _state_of(answer: Mapping[str, Any], key: str) -> object:
    inner = answer.get(key)
    return inner.get("state") if isinstance(inner, Mapping) else None


def ai_image_settled(answer: Mapping[str, Any]) -> bool:
    """``{generation: {state}}`` is terminal."""
    return _state_of(answer, "generation") in AI_GENERATION_TERMINAL_STATES


def ai_workflow_run_settled(answer: Mapping[str, Any]) -> bool:
    """``{run: {state}}`` of a workflow run is terminal."""
    return _state_of(answer, "run") in AI_WORKFLOW_RUN_TERMINAL_STATES


def ai_automation_run_settled(answer: Mapping[str, Any]) -> bool:
    """``{run: {state}, counts, targets}`` of an automation run is terminal."""
    return _state_of(answer, "run") in AI_AUTOMATION_RUN_TERMINAL_STATES


def content_settled(answer: Mapping[str, Any]) -> bool:
    """``{item}`` (``getContent``) left its scheduled draft: published or archived, unscheduled, or blocked.

    A scheduled post is a ``DRAFT`` with ``scheduledAt``; the publisher makes it ``PUBLISHED``. A
    ``publishBlockedReason`` (standing, review, missing media) ends the wait too — the post will not publish
    on its own; nor will a draft whose schedule was removed.
    """
    item = answer.get("item")
    if not isinstance(item, Mapping):
        return False
    if item.get("status") != "DRAFT":
        return True
    return item.get("scheduledAt") is None or bool(item.get("publishBlockedReason"))
