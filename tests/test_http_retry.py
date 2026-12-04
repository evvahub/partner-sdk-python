from __future__ import annotations

import random
import re
import socket
from datetime import UTC, datetime, timedelta

import pytest

from conftest import CLIENT_ID, CLIENT_SECRET, Sleeps
from evva_partner import (
    ApiError,
    AsyncEvvaPartnerClient,
    BadRequestError,
    ClientSecretBasic,
    ConflictError,
    CursorExpiredError,
    EvvaPartnerClient,
    IdempotencyConflictError,
    NetworkError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitedError,
    RetryPolicy,
    ServerError,
    WebhooksMovedError,
)
from evva_partner.contract import APP_ME_PATH, EVENTS_PATH
from evva_partner.retry import is_retry_eligible, parse_retry_after, retry_delay
from mock_http import MockServer, Resp

SEND = "/partner/v1/accounts/cr_1/conversations/cv_1/messages"
UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")


def test_full_jitter_stays_inside_the_exponential_ceiling() -> None:
    policy = RetryPolicy(base_delay=0.5, max_delay=4.0)
    rng = random.Random(7)
    for attempt, ceiling in [(1, 0.5), (2, 1.0), (3, 2.0), (4, 4.0), (9, 4.0)]:
        samples = [policy.backoff(attempt, rng) for _ in range(500)]
        assert all(0.0 <= s <= ceiling for s in samples)
        assert max(samples) > ceiling * 0.8  # really spread over the whole range ("full" jitter)
        assert min(samples) < ceiling * 0.2


def test_retry_after_parsing() -> None:
    assert parse_retry_after("3") == 3.0
    assert parse_retry_after(" 1.5 ") == 1.5
    assert parse_retry_after("-4") == 0.0
    assert parse_retry_after(None) is None
    assert parse_retry_after("soon") is None
    now = datetime(2026, 12, 1, 10, 0, 0, tzinfo=UTC)
    later = (now + timedelta(seconds=30)).strftime("%a, %d %b %Y %H:%M:%S GMT")
    assert parse_retry_after(later, now=now) == 30.0


class _HalfRng(random.Random):
    """A deterministic RNG: ``uniform(a, b)`` is the midpoint."""

    def uniform(self, a: float, b: float) -> float:
        return a + (b - a) / 2


def test_retry_after_longer_than_the_cap_is_not_waited_for() -> None:
    policy = RetryPolicy(max_retry_after=10.0)
    # The hint is a floor plus a full jitter over one base step (0.25 s by default).
    assert retry_delay(policy, 1, 5.0, _HalfRng()) == 5.125
    assert retry_delay(policy, 1, 11.0) is None


def test_the_backoff_contract_is_deterministic_with_an_injected_rng() -> None:
    """Exponential backoff + FULL jitter, capped; the numbers of the TS and Go SDKs."""
    policy = RetryPolicy(base_delay=0.25, max_delay=1.0)
    assert [retry_delay(policy, n, None, _HalfRng()) for n in (1, 2, 3, 4)] == [0.125, 0.25, 0.5, 0.5]
    assert retry_delay(policy, 1, 2.0, _HalfRng()) == 2.125
    assert RetryPolicy().base_delay == 0.25
    assert RetryPolicy().max_delay == 20.0
    assert RetryPolicy().max_retry_after == 60.0


def test_eligibility_rule() -> None:
    assert is_retry_eligible("GET", has_idempotency_key=False)
    assert is_retry_eligible("head", has_idempotency_key=False)
    assert not is_retry_eligible("POST", has_idempotency_key=False)
    assert not is_retry_eligible("DELETE", has_idempotency_key=False)
    assert is_retry_eligible("POST", has_idempotency_key=True)


def test_safe_get_is_retried_on_503_and_honours_retry_after(
    server: MockServer, client: EvvaPartnerClient, sleeps: Sleeps
) -> None:
    server.on(
        "GET",
        APP_ME_PATH,
        Resp(503, {"code": "UNAVAILABLE", "error": "down"}, headers={"Retry-After": "3"}),
        Resp(200, {"ok": True}),
    )
    assert dict(client.app.me()) == {"ok": True}
    assert sleeps.honoured([3.0]), sleeps.calls
    calls = server.calls("GET", APP_ME_PATH)
    assert len(calls) == 2
    assert calls[0].header("x-request-id") == calls[1].header("x-request-id")
    assert UUID_RE.match(calls[0].header("x-request-id") or "")


def test_429_retry_after_then_success(server: MockServer, client: EvvaPartnerClient, sleeps: Sleeps) -> None:
    server.on(
        "GET",
        APP_ME_PATH,
        Resp(429, {"code": "RATE_LIMITED", "error": "slow"}, headers={"Retry-After": "1"}),
        Resp(200, {}),
    )
    client.app.me()
    assert sleeps.honoured([1.0]), sleeps.calls


def test_retries_stop_at_max_attempts_with_a_typed_error(
    server: MockServer, client: EvvaPartnerClient, sleeps: Sleeps
) -> None:
    server.on(
        "GET",
        APP_ME_PATH,
        Resp(
            429, {"code": "RATE_LIMITED", "error": "slow", "requestId": "r-9"}, headers={"Retry-After": "4"}
        ),
    )
    with pytest.raises(RateLimitedError) as info:
        client.app.me()
    assert info.value.retry_after == 4.0
    assert info.value.request_id == "r-9"
    assert len(server.calls("GET", APP_ME_PATH)) == 3
    assert sleeps.honoured([4.0, 4.0]), sleeps.calls


def test_backoff_is_used_without_retry_after(
    server: MockServer, client: EvvaPartnerClient, sleeps: Sleeps
) -> None:
    server.on("GET", APP_ME_PATH, Resp(502, {}), Resp(500, {}), Resp(200, {}))
    client.app.me()
    assert len(sleeps.calls) == 2
    assert all(0.0 <= s <= 0.05 for s in sleeps.calls)


def test_non_idempotent_request_without_a_key_is_never_retried(
    server: MockServer, client: EvvaPartnerClient, sleeps: Sleeps
) -> None:
    server.on("POST", SEND, Resp(503, {"code": "UNAVAILABLE", "error": "down"}), Resp(201, {"message": {}}))
    with pytest.raises(ServerError):
        client.request("POST", SEND, json={"body": "hi"})
    (call,) = server.calls("POST", SEND)
    assert call.header("idempotency-key") is None
    assert sleeps.calls == []


def test_mutation_gets_one_key_reused_by_every_retry(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("POST", SEND, Resp(503, {}), Resp(500, {}), Resp(201, {"message": {"id": "m1"}}))
    assert dict(client.messages.send_text("cr_1", "cv_1", "hello")) == {"id": "m1"}
    calls = server.calls("POST", SEND)
    keys = {c.header("idempotency-key") for c in calls}
    assert len(calls) == 3
    assert len(keys) == 1
    (key,) = keys
    assert key is not None
    assert len(key) == 36  # UUID v4


def test_distinct_logical_calls_get_distinct_keys(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("POST", SEND, Resp(201, {"message": {}}))
    client.messages.send_text("cr_1", "cv_1", "a")
    client.messages.send_text("cr_1", "cv_1", "b")
    keys = [c.header("idempotency-key") for c in server.calls("POST", SEND)]
    assert len(set(keys)) == 2


def test_caller_supplied_idempotency_key_is_used_and_validated(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on("POST", SEND, Resp(201, {"message": {}}))
    client.messages.send_text("cr_1", "cv_1", "a", idempotency_key="order-42_reply")
    assert server.calls("POST", SEND)[0].header("idempotency-key") == "order-42_reply"
    with pytest.raises(ValueError, match="idempotency_key"):
        client.messages.send_text("cr_1", "cv_1", "a", idempotency_key="has space")


def test_idempotency_in_progress_is_retried_with_retry_after(
    server: MockServer, client: EvvaPartnerClient, sleeps: Sleeps
) -> None:
    server.on(
        "POST",
        SEND,
        Resp(409, {"code": "IDEMPOTENCY_IN_PROGRESS", "error": "busy"}, headers={"Retry-After": "1"}),
        Resp(200, {"message": {"id": "m1"}}),
    )
    assert dict(client.messages.send_text("cr_1", "cv_1", "x")) == {"id": "m1"}
    assert sleeps.honoured([1.0]), sleeps.calls


def test_idempotency_key_reuse_is_a_typed_conflict_and_not_retried(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on("POST", SEND, Resp(409, {"code": "IDEMPOTENCY_KEY_REUSED", "error": "different request"}))
    with pytest.raises(IdempotencyConflictError) as info:
        client.messages.send_text("cr_1", "cv_1", "x", idempotency_key="k1")
    assert info.value.code == "IDEMPOTENCY_KEY_REUSED"
    assert len(server.calls("POST", SEND)) == 1


@pytest.mark.parametrize(
    ("status", "body", "cls"),
    [
        (400, {"code": "INVALID_REQUEST", "error": "bad", "details": {"body": ["x"]}}, BadRequestError),
        (403, {"code": "SCOPE_REQUIRED", "error": "no"}, PermissionDeniedError),
        (404, {"code": "NOT_FOUND", "error": "gone"}, NotFoundError),
        (409, {"code": "LEASE_FENCED", "error": "stale lease"}, ConflictError),
        (410, {"code": "CURSOR_EXPIRED", "error": "too old"}, CursorExpiredError),
        # The deprecated legacy staff-only webhook registration route answers 410 WEBHOOKS_MOVED.
        (410, {"code": "WEBHOOKS_MOVED", "error": "managed per application"}, WebhooksMovedError),
        (418, {"code": "TEAPOT", "error": "?"}, ApiError),
    ],
)
def test_error_envelope_maps_to_typed_errors(
    server: MockServer, client: EvvaPartnerClient, status: int, body: dict[str, object], cls: type[ApiError]
) -> None:
    server.on("GET", EVENTS_PATH, Resp(status, {**body, "requestId": "req-123"}))
    with pytest.raises(cls) as info:
        client.events.list()
    error = info.value
    assert type(error) is cls
    assert error.status == status
    assert error.code == body["code"]
    assert error.message == body["error"]
    assert error.request_id == "req-123"
    assert error.details == body.get("details")
    assert "req-123" in str(error)
    assert len(server.calls("GET", EVENTS_PATH)) == 1


def test_request_id_falls_back_to_the_response_header(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on(
        "GET", EVENTS_PATH, Resp(404, {"code": "NOT_FOUND", "error": "x"}, headers={"X-Request-Id": "hdr-1"})
    )
    with pytest.raises(NotFoundError) as info:
        client.events.list()
    assert info.value.request_id == "hdr-1"


def test_non_json_error_body_is_bounded_and_redacted(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on(
        "GET",
        EVENTS_PATH,
        Resp(
            400,
            body=b"<html>Bearer evpa_live_secret123 " + b"x" * 5000 + b"</html>",
            headers={"Content-Type": "text/html"},
        ),
    )
    with pytest.raises(BadRequestError) as info:
        client.events.list()
    assert isinstance(info.value.body, str)
    assert len(info.value.body) <= 512
    assert "evpa_live_secret123" not in info.value.body


def test_network_failure_is_retried_for_safe_requests_then_raised(sleeps: Sleeps) -> None:
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()  # nothing listens here now
    c = EvvaPartnerClient(
        base_url=f"http://127.0.0.1:{port}",
        auth=ClientSecretBasic(CLIENT_ID, CLIENT_SECRET),
        retry=RetryPolicy(max_attempts=3, base_delay=0.0, max_delay=0.0),
        sleep=sleeps,
    )
    with c, pytest.raises(NetworkError):
        c.app.me()
    assert len(sleeps.calls) == 2  # the token request (safe to repeat) was retried, then gave up


def test_timeout_is_a_network_error(server: MockServer, sleeps: Sleeps) -> None:
    server.on("GET", APP_ME_PATH, Resp(200, {}, delay=1.0))
    c = EvvaPartnerClient(
        base_url=server.url,
        auth=ClientSecretBasic(CLIENT_ID, CLIENT_SECRET),
        retry=RetryPolicy(max_attempts=1),
        sleep=sleeps,
        timeout=0.2,
    )
    with c, pytest.raises(NetworkError) as info:
        c.app.me()
    assert info.value.timeout is True


def test_custom_request_id_is_sent_and_validated(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("GET", APP_ME_PATH, Resp(200, {}))
    client.request("GET", APP_ME_PATH, request_id="trace.abc-1")
    assert server.calls("GET", APP_ME_PATH)[0].header("x-request-id") == "trace.abc-1"
    with pytest.raises(ValueError, match="request id"):
        client.request("GET", APP_ME_PATH, request_id="bad id\r\n")


def test_redirects_are_not_followed(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("GET", APP_ME_PATH, Resp(302, {}, headers={"Location": "https://elsewhere.example/steal"}))
    with pytest.raises(ApiError) as info:
        client.app.me()
    assert info.value.status == 302


async def test_async_client_retries_identically(
    server: MockServer, aclient: AsyncEvvaPartnerClient, sleeps: Sleeps
) -> None:
    server.on("POST", SEND, Resp(503, {}, headers={"Retry-After": "2"}), Resp(201, {"message": {"id": "a1"}}))
    assert dict(await aclient.messages.send_text("cr_1", "cv_1", "x")) == {"id": "a1"}
    calls = server.calls("POST", SEND)
    assert len({c.header("idempotency-key") for c in calls}) == 1
    assert sleeps.honoured([2.0]), sleeps.calls
    server.on("POST", SEND, Resp(503, {}))
    with pytest.raises(ServerError):
        await aclient.request("POST", SEND, json={"body": "x"})
