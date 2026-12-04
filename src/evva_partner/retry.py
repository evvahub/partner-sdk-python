"""Retry policy: which requests may be retried, and how long to wait.

The rule is narrow on purpose:

* a request is retried only if repeating it cannot repeat a side effect — a safe method (``GET``,
  ``HEAD``, ``OPTIONS``) or a mutation that carries an ``Idempotency-Key`` (the server answers a repeat of
  the same key with the same outcome);
* only on outcomes that say "try again": a network failure, ``408``, ``429``, ``500``, ``502``, ``503``,
  ``504`` and ``409 IDEMPOTENCY_IN_PROGRESS`` (the first attempt with this key is still running);
* ``Retry-After`` from the server (429/503 load shedding, 409 in progress) is a FLOOR: the wait is the hint
  plus a full jitter over one base step, so a fleet told "5 s" does not come back in the same millisecond. A
  server asking for longer than :attr:`RetryPolicy.max_retry_after` is not waited for: the typed error is
  raised instead;
* otherwise exponential backoff with *full jitter*: ``uniform(0, min(max_delay, base * 2**(n-1)))``.

Parity: the statuses and the defaults — 4 attempts, 250 ms base, 20 s cap, 60 s longest ``Retry-After`` —
are the TypeScript and Go SDKs'. Python used to add ``425`` and default to 0.5 s / 30 s / 120 s.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

from . import contract

SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})

DEFAULT_RETRY_STATUSES = frozenset({408, 429, 500, 502, 503, 504})


@dataclass(frozen=True)
class RetryPolicy:
    """How many times, and when, a retry-eligible request is repeated.

    ``max_attempts`` counts the first attempt: ``max_attempts=1`` disables retries.
    """

    max_attempts: int = 4
    base_delay: float = 0.25
    max_delay: float = 20.0
    max_retry_after: float = 60.0
    retry_statuses: frozenset[int] = field(default_factory=lambda: DEFAULT_RETRY_STATUSES)
    retry_network_errors: bool = True

    def __post_init__(self) -> None:
        if self.max_attempts < 1:
            raise ValueError("max_attempts must be >= 1")
        if self.base_delay < 0 or self.max_delay < 0 or self.max_retry_after < 0:
            raise ValueError("delays must be >= 0")

    def backoff(self, attempt: int, rng: random.Random | None = None) -> float:
        """Full-jitter delay before retry number ``attempt`` (1-based)."""
        ceiling = min(self.max_delay, self.base_delay * (2 ** max(0, attempt - 1)))
        return (rng or random).uniform(0.0, ceiling)


NO_RETRY = RetryPolicy(max_attempts=1)


def is_retry_eligible(method: str, *, has_idempotency_key: bool) -> bool:
    """May this request be sent twice? Safe methods always; mutations only with an Idempotency-Key."""
    return method.upper() in SAFE_METHODS or has_idempotency_key


def is_retryable_status(policy: RetryPolicy, status: int, code: str | None) -> bool:
    if status == 409:
        return code == contract.CODE_IDEMPOTENCY_IN_PROGRESS
    return status in policy.retry_statuses


def parse_retry_after(value: str | None, *, now: datetime | None = None) -> float | None:
    """``Retry-After`` as seconds (delta-seconds or an HTTP-date), or ``None`` when absent/unparseable."""
    if value is None:
        return None
    text = value.strip()
    if not text:
        return None
    try:
        seconds = float(text)
    except ValueError:
        pass
    else:
        return max(0.0, seconds) if seconds == seconds else None  # NaN guard
    try:
        when = parsedate_to_datetime(text)
    except (TypeError, ValueError, IndexError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=UTC)
    reference = now or datetime.now(UTC)
    return max(0.0, (when - reference).total_seconds())


def retry_delay(
    policy: RetryPolicy, attempt: int, retry_after: float | None, rng: random.Random | None = None
) -> float | None:
    """Seconds to wait before retry ``attempt`` (1-based), or ``None`` if the server asked for too long.

    THE BACKOFF CONTRACT of every official SDK (TypeScript, Go, PHP): full jitter over
    ``min(max, base * 2**(n-1))``; a ``Retry-After`` is a floor plus a full jitter over one base step.
    """
    if retry_after is not None:
        if retry_after > policy.max_retry_after:
            return None
        return retry_after + policy.backoff(1, rng)
    return policy.backoff(attempt, rng)
