"""Polling with backoff for statuses without events — pinned with a fake clock."""

from __future__ import annotations

import pytest

from evva_partner import (
    NotFoundError,
    PollTimeoutError,
    RateLimitedError,
    ServerError,
    async_wait_for,
    wait_for,
)
from evva_partner.polling import poll_delay


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0
        self.waits: list[float] = []

    def clock(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.waits.append(seconds)
        self.now += seconds

    async def async_sleep(self, seconds: float) -> None:
        self.sleep(seconds)


def test_exponential_full_jitter_under_a_30_s_ceiling_stops_on_the_terminal_state() -> None:
    fake = FakeClock()
    states = iter(["PROCESSING"] * 7 + ["READY"])
    result = wait_for(
        lambda: next(states),
        until=lambda s: s == "READY",
        sleep=fake.sleep,
        clock=fake.clock,
        random=lambda: 1.0,
    )
    assert result == "READY"
    assert fake.waits == [1, 2, 4, 8, 16, 30, 30]


def test_never_a_tight_loop() -> None:
    fake = FakeClock()
    calls = iter(range(1, 10))
    wait_for(
        lambda: next(calls), until=lambda n: n == 3, sleep=fake.sleep, clock=fake.clock, random=lambda: 0.0
    )
    assert fake.waits == [0.5, 0.5]
    assert poll_delay(3, random=lambda: 0.5) == 2


def test_429_and_503_wait_at_least_retry_after_other_errors_end_the_poll() -> None:
    fake = FakeClock()
    answers: list[object] = [
        RateLimitedError("slow down", status=429, code="RATE_LIMITED", retry_after=7.0),
        ServerError("busy", status=503, code="UNAVAILABLE", retry_after=12.0),
        "DONE",
    ]

    def fetch() -> object:
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    assert (
        wait_for(fetch, until=lambda s: s == "DONE", sleep=fake.sleep, clock=fake.clock, random=lambda: 0)
        == "DONE"
    )
    assert fake.waits == [7.0, 12.0]
    missing = NotFoundError("gone", status=404, code="NOT_FOUND")

    def gone() -> object:
        raise missing

    with pytest.raises(NotFoundError):
        wait_for(gone, until=lambda _: True, sleep=fake.sleep, clock=fake.clock)


def test_gives_up_past_max_wait_with_the_last_value() -> None:
    fake = FakeClock()
    with pytest.raises(PollTimeoutError) as info:
        wait_for(
            lambda: "PROCESSING",
            until=lambda _: False,
            max_wait=10,
            sleep=fake.sleep,
            clock=fake.clock,
            random=lambda: 1.0,
        )
    assert info.value.last_value == "PROCESSING"
    assert sum(fake.waits) <= 10


async def test_the_async_poller_has_the_same_schedule() -> None:
    fake = FakeClock()
    states = iter(["QUEUED", "RUNNING", "SUCCEEDED"])

    async def fetch() -> str:
        return next(states)

    result = await async_wait_for(
        fetch, until=lambda s: s == "SUCCEEDED", sleep=fake.async_sleep, clock=fake.clock, random=lambda: 1.0
    )
    assert result == "SUCCEEDED"
    assert fake.waits == [1, 2]
