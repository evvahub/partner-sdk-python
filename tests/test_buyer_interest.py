"""Buyer interest (openapi 1.5.0, asyncapi 1.6.0): the helpers, their typed refusals and the event.

``client.buyer_interest`` (list / iter / get / open_conversation) and ``client.sandbox.simulate_interest``
send exactly what the description declares — method, path, query, body, ``Idempotency-Key`` only where it is
declared — the 409 ``BUYER_NOT_CONTACTABLE`` and 429 ``COLD_CONTACT_LIMIT_REACHED`` refusals are typed and
never retried, and the ``buyer.interest`` event's ``data`` is typed on every transport.
"""

from __future__ import annotations

import base64
import json
import typing
from datetime import UTC, date, datetime
from typing import Any

import pytest

from conftest import Sleeps
from evva_partner import (
    AsyncEvvaPartnerClient,
    ConflictError,
    EvvaPartnerClient,
    NotFoundError,
    RateLimitedError,
    buyer_interest_of,
    contact_refusal_of,
    parse_event,
    schemas,
    verify_webhook,
)
from evva_partner import contract as c
from evva_partner.webhooks import sign
from mock_http import MockServer, Recorded, Resp

ACC = "/partner/v1/accounts/cr_1"
LIST = f"{ACC}/buyer-interest"
BUYER = "buyer_Q7mK2vX9pL4nR8sT1wZ3yB"
DETAIL = f"{ACC}/buyers/{BUYER}/interest"
OPEN = f"{ACC}/buyers/{BUYER}/conversation"
SIMULATE = "/partner/v1/sandbox/creators/cr_1/simulate/interest"


def summary(buyer_ref: str, *, eligible: bool = True, reason: str | None = None) -> dict[str, Any]:
    return {
        "buyerRef": buyer_ref,
        "fanRef": None,
        "firstSeenAt": "2026-12-19T18:00:00.000Z",
        "lastSeenAt": "2026-12-22T09:00:00.000Z",
        "signals": {"profile_viewed": {"count": 3, "lastAt": "2026-12-22T09:00:00.000Z"}},
        "isFollower": True,
        "isSubscriber": False,
        "conversationId": None,
        "contact": {"eligible": eligible, "reason": reason},
    }


def paged(pages: dict[str | None, dict[str, Any]]) -> Any:
    def respond(req: Recorded) -> Resp:
        return Resp(200, pages[req.query.get("cursor")])

    return respond


# ── the contract ─────────────────────────────────────────────────────────────────────────────────────────


def test_the_vocabularies_are_the_descriptions() -> None:
    assert typing.get_args(schemas.BuyerInterestSignal) == c.BUYER_INTEREST_SIGNALS
    assert typing.get_args(schemas.BuyerContactRefusal) == c.BUYER_CONTACT_REFUSALS
    assert set(c.BUYER_INTEREST_CONTENT_SIGNALS) <= set(c.BUYER_INTEREST_SIGNALS)
    assert c.SCOPE_READ_BUYER_INTEREST in c.APPLICATION_SCOPES
    assert c.SCOPE_READ_BUYER_INTEREST in typing.get_args(schemas.ApplicationScope)
    assert c.EVENT_BUYER_INTEREST in c.EVENT_TYPES
    assert c.EVENT_BUYER_INTEREST in typing.get_args(schemas.IntegrationEventType)


def test_the_operations_are_in_the_table_with_their_scopes_and_keys() -> None:
    expected: dict[str, tuple[str, str, tuple[str, ...], str | None]] = {
        "listBuyerInterest": ("GET", c.BUYER_INTEREST_PATH, ("read:buyer_interest",), None),
        "getBuyerInterest": ("GET", c.BUYER_INTEREST_DETAIL_PATH, ("read:buyer_interest",), None),
        "openBuyerConversation": (
            "POST",
            c.BUYER_CONVERSATION_PATH,
            ("read:buyer_interest", "write:messages"),
            None,
        ),
        "simulateSandboxInterest": (
            "POST",
            c.SANDBOX_SIMULATE_INTEREST_PATH,
            ("read:buyer_interest",),
            "optional",
        ),
    }
    for operation_id, (method, template, scopes, idempotency) in expected.items():
        operation = c.OPERATIONS[operation_id]
        spec = c.OPERATION_SPECS_BY_ID[operation_id]
        assert (operation.method, operation.path, operation.status) == (method, template, c.STATUS_SERVED)
        assert (spec.scopes, spec.idempotency) == (scopes, idempotency), operation_id
    assert c.OPERATIONS["openBuyerConversation"].openapi_path.endswith("/buyers/{buyerRef}/conversation")


# ── list and iterate ─────────────────────────────────────────────────────────────────────────────────────


def test_list_sends_the_window_signal_cursor_and_limit(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("GET", LIST, Resp(200, {"items": [summary(BUYER)], "nextCursor": "n1"}))
    page = client.buyer_interest.list(
        "cr_1", since=date(2026, 12, 15), signal="content_liked", cursor="c0", limit=25
    )
    assert [s["buyerRef"] for s in page.items] == [BUYER]
    assert page.next_cursor == "n1"
    assert not page.is_last
    client.buyer_interest.list("cr_1", since=datetime(2026, 12, 15, 8, 30, tzinfo=UTC))
    client.buyer_interest.list("cr_1", since="2026-12-15T00:00:00.000Z")
    client.buyer_interest.list("cr_1")
    calls = server.calls("GET", LIST)
    assert [r.query for r in calls] == [
        {"since": "2026-12-15", "signal": "content_liked", "cursor": "c0", "limit": "25"},
        {"since": "2026-12-15T08:30:00.000Z"},
        {"since": "2026-12-15T00:00:00.000Z"},
        {},
    ]
    assert all(r.header("idempotency-key") is None for r in calls)


def test_iter_keeps_reading_through_short_and_empty_pages_until_next_cursor_is_null(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on(
        "GET",
        LIST,
        paged(
            {
                None: {"items": [summary("buyer_a"), summary("buyer_b")], "nextCursor": "p2"},
                "p2": {"items": [], "nextCursor": "p3"},
                "p3": {"items": [summary("buyer_c")], "nextCursor": None},
            }
        ),
    )
    refs = [s["buyerRef"] for s in client.buyer_interest.iter("cr_1", signal="followed", limit=2)]
    assert refs == ["buyer_a", "buyer_b", "buyer_c"]
    assert [r.query for r in server.calls("GET", LIST)] == [
        {"signal": "followed", "limit": "2"},
        {"signal": "followed", "cursor": "p2", "limit": "2"},
        {"signal": "followed", "cursor": "p3", "limit": "2"},
    ]


def test_the_generated_iterator_pages_the_same_way(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on(
        "GET",
        LIST,
        paged(
            {
                None: {"items": [summary("buyer_a")], "nextCursor": "p2"},
                "p2": {"items": [summary("buyer_b")], "nextCursor": None},
            }
        ),
    )
    refs = [s["buyerRef"] for s in client.operations.iter_list_buyer_interest("cr_1", since="2026-12-15")]
    assert refs == ["buyer_a", "buyer_b"]
    assert [r.query.get("cursor") for r in server.calls("GET", LIST)] == [None, "p2"]


@pytest.mark.parametrize("limit", [0, 101, -1])
def test_a_limit_outside_1_to_100_is_refused_before_a_request(
    server: MockServer, client: EvvaPartnerClient, limit: int
) -> None:
    with pytest.raises(ValueError, match="limit"):
        client.buyer_interest.list("cr_1", limit=limit)
    assert server.calls("GET", LIST) == []


def test_bad_arguments_are_refused_before_a_request(server: MockServer, client: EvvaPartnerClient) -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        client.buyer_interest.list("cr_1", since=datetime(2026, 12, 15))
    with pytest.raises(ValueError, match="signal"):
        client.buyer_interest.list("cr_1", signal="")
    with pytest.raises(ValueError, match="buyer_ref"):
        client.buyer_interest.get("cr_1", "")
    assert server.requests == []


def test_contact_refusal_of_reads_the_summary() -> None:
    assert contact_refusal_of(summary(BUYER)) is None
    assert contact_refusal_of(summary(BUYER, eligible=False, reason="PROMOTIONAL_OPT_OUT")) == (
        "PROMOTIONAL_OPT_OUT"
    )
    assert contact_refusal_of(summary(BUYER, eligible=False, reason="SOME_NEW_REASON")) == "SOME_NEW_REASON"
    assert contact_refusal_of({}) is None


# ── one buyer ────────────────────────────────────────────────────────────────────────────────────────────


def test_get_sends_the_buyer_ref_and_since(server: MockServer, client: EvvaPartnerClient) -> None:
    detail = {
        "interest": summary(BUYER),
        "days": [
            {"day": "2026-12-22", "signal": "content_liked", "count": 4, "lastAt": "2026-12-22T09:00:00.000Z"}
        ],
    }
    server.on("GET", DETAIL, Resp(200, detail))
    got = client.buyer_interest.get("cr_1", BUYER, since=date(2026, 12, 15))
    assert got["interest"]["buyerRef"] == BUYER
    assert got["days"][0]["count"] == 4
    (call,) = server.calls("GET", DETAIL)
    assert call.query == {"since": "2026-12-15"}


def test_get_of_an_unknown_buyer_is_not_found(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("GET", DETAIL, Resp(404, {"code": "NOT_FOUND", "error": "Buyer not found", "requestId": "r1"}))
    with pytest.raises(NotFoundError) as info:
        client.buyer_interest.get("cr_1", BUYER)
    assert (info.value.code, info.value.request_id) == ("NOT_FOUND", "r1")


def test_a_buyer_ref_is_percent_encoded_into_the_path(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("GET", f"{ACC}/buyers/a%2Fb/interest", Resp(200, {"interest": summary("a/b"), "days": []}))
    assert client.buyer_interest.get("cr_1", "a/b")["days"] == []


# ── first contact ────────────────────────────────────────────────────────────────────────────────────────


def test_open_conversation_posts_no_body_and_no_idempotency_key(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on("POST", OPEN, Resp(200, {"conversationId": "cv_9", "opened": True, "coldContact": True}))
    opened = client.buyer_interest.open_conversation("cr_1", BUYER)
    assert opened == {"conversationId": "cv_9", "opened": True, "coldContact": True}
    (call,) = server.calls("POST", OPEN)
    assert call.body == b""
    assert call.header("idempotency-key") is None


@pytest.mark.parametrize("reason", c.BUYER_CONTACT_REFUSALS)
def test_a_buyer_not_contactable_is_a_conflict_with_its_reason_and_never_retried(
    server: MockServer, client: EvvaPartnerClient, reason: str
) -> None:
    server.on(
        "POST",
        OPEN,
        Resp(
            409,
            {
                "code": "BUYER_NOT_CONTACTABLE",
                "error": "This buyer cannot be contacted first",
                "details": {"reason": reason},
                "requestId": "r409",
            },
        ),
    )
    with pytest.raises(ConflictError) as info:
        client.buyer_interest.open_conversation("cr_1", BUYER)
    # The error kind the four SDKs share for an unlisted 409 (SDKX golden kind "Conflict"), not a subclass.
    assert type(info.value) is ConflictError
    assert info.value.reason == reason
    assert (info.value.status, info.value.code, info.value.request_id) == (
        409,
        c.CODE_BUYER_NOT_CONTACTABLE,
        "r409",
    )
    assert len(server.calls("POST", OPEN)) == 1


def test_the_reason_is_none_without_details(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on(
        "POST",
        OPEN,
        Resp(409, {"code": "BUYER_NOT_CONTACTABLE", "error": "no"}),
        Resp(409, {"code": "BUYER_NOT_CONTACTABLE", "error": "no", "details": {"reason": 7}}),
    )
    for _ in range(2):
        with pytest.raises(ConflictError) as info:
            client.buyer_interest.open_conversation("cr_1", BUYER)
        assert info.value.reason is None


def test_the_cold_contact_limit_carries_retry_after_and_is_never_retried(
    server: MockServer, client: EvvaPartnerClient, sleeps: Sleeps
) -> None:
    server.on(
        "POST",
        OPEN,
        Resp(
            429,
            {
                "code": "COLD_CONTACT_LIMIT_REACHED",
                "error": "The daily limit of first contacts is reached",
                "details": {"retryAfterSec": 4320},
                "requestId": "r429",
            },
            headers={"Retry-After": "4320"},
        ),
    )
    with pytest.raises(RateLimitedError) as info:
        client.buyer_interest.open_conversation("cr_1", BUYER)
    assert type(info.value) is RateLimitedError
    assert info.value.code == c.CODE_COLD_CONTACT_LIMIT_REACHED
    assert info.value.retry_after == 4320
    assert info.value.details == {"retryAfterSec": 4320}
    assert len(server.calls("POST", OPEN)) == 1
    assert sleeps.calls == []


def test_the_generated_operation_raises_the_same_errors(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on(
        "POST",
        OPEN,
        Resp(409, {"code": "BUYER_NOT_CONTACTABLE", "error": "no", "details": {"reason": "MUTED"}}),
    )
    with pytest.raises(ConflictError) as info:
        client.operations.open_buyer_conversation("cr_1", BUYER)
    assert info.value.reason == "MUTED"
    assert len(server.calls("POST", OPEN)) == 1


def test_the_reason_of_other_conflicts_is_their_details_reason_or_none(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    send = f"{ACC}/conversations/cv_1/messages"
    server.on("POST", send, Resp(409, {"code": "CONVERSATION_ADVANCED", "error": "newer message"}))
    with pytest.raises(ConflictError) as info:
        client.messages.send_text("cr_1", "cv_1", "hi", idempotency_key="k1")
    assert info.value.reason is None


# ── the sandbox simulation ───────────────────────────────────────────────────────────────────────────────


def test_simulate_interest_sends_its_body_under_an_idempotency_key(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    simulation = {
        "sandbox": True,
        "kind": "interest",
        "sourceEvents": ["engagement.reaction.changed"],
        "events": [{"type": "buyer.interest", "conversationId": None}],
        "conversationId": None,
        "messageId": None,
    }
    server.on("POST", SIMULATE, Resp(201, simulation))
    assert client.sandbox.simulate_interest("cr_1", "content_liked", content_id="ct_1") == simulation
    client.sandbox.simulate_interest(
        "cr_1", "profile_viewed", conversation_id="cv_1", idempotency_key="sim_1"
    )
    client.sandbox.simulate_interest("cr_1", "commented")
    first, second, third = server.calls("POST", SIMULATE)
    assert first.json == {"signal": "content_liked", "contentId": "ct_1"}
    assert second.json == {"signal": "profile_viewed", "conversationId": "cv_1"}
    assert third.json == {"signal": "commented"}
    assert first.header("idempotency-key")
    assert c.IDEMPOTENCY_KEY_PATTERN.match(first.header("idempotency-key") or "")
    assert second.header("idempotency-key") == "sim_1"


@pytest.mark.parametrize("signal", c.BUYER_INTEREST_CONTENT_SIGNALS)
def test_a_content_signal_without_content_id_is_refused_before_a_request(
    server: MockServer, client: EvvaPartnerClient, signal: str
) -> None:
    with pytest.raises(ValueError, match="content_id"):
        client.sandbox.simulate_interest("cr_1", signal)
    assert server.calls("POST", SIMULATE) == []


def test_a_missing_post_is_not_found(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on(
        "POST", SIMULATE, Resp(404, {"code": "CONTENT_NOT_FOUND", "error": "Not one of this creator's posts"})
    )
    with pytest.raises(NotFoundError) as info:
        client.sandbox.simulate_interest("cr_1", "content_saved", content_id="ct_x")
    assert info.value.code == c.CODE_CONTENT_NOT_FOUND


# ── the async client ─────────────────────────────────────────────────────────────────────────────────────


async def test_async_list_iter_get_open_and_simulate(
    server: MockServer, aclient: AsyncEvvaPartnerClient
) -> None:
    server.on(
        "GET",
        LIST,
        paged(
            {
                None: {"items": [summary("buyer_a")], "nextCursor": "p2"},
                "p2": {"items": [], "nextCursor": "p3"},
                "p3": {"items": [summary("buyer_b")], "nextCursor": None},
            }
        ),
    )
    server.on("GET", DETAIL, Resp(200, {"interest": summary(BUYER), "days": []}))
    server.on("POST", OPEN, Resp(200, {"conversationId": "cv_1", "opened": False, "coldContact": False}))
    server.on("POST", SIMULATE, Resp(201, {"sandbox": True, "kind": "interest", "events": []}))
    page = await aclient.buyer_interest.list("cr_1", since=date(2026, 12, 20), limit=1)
    assert page.next_cursor == "p2"
    refs = [s["buyerRef"] async for s in aclient.buyer_interest.iter("cr_1", signal="commented")]
    assert refs == ["buyer_a", "buyer_b"]
    assert (await aclient.buyer_interest.get("cr_1", BUYER, since="2026-12-20"))["interest"][
        "buyerRef"
    ] == BUYER
    assert (await aclient.buyer_interest.open_conversation("cr_1", BUYER))["opened"] is False
    assert (await aclient.sandbox.simulate_interest("cr_1", "followed"))["kind"] == "interest"
    queries = [r.query for r in server.calls("GET", LIST)]
    assert queries[0] == {"since": "2026-12-20", "limit": "1"}
    assert [q.get("cursor") for q in queries[1:]] == [None, "p2", "p3"]
    assert server.calls("GET", DETAIL)[0].query == {"since": "2026-12-20"}
    (opened,) = server.calls("POST", OPEN)
    assert (opened.body, opened.header("idempotency-key")) == (b"", None)
    (simulated,) = server.calls("POST", SIMULATE)
    assert simulated.json == {"signal": "followed"}
    assert simulated.header("idempotency-key")


async def test_async_refusals_are_typed_and_never_retried(
    server: MockServer, aclient: AsyncEvvaPartnerClient
) -> None:
    server.on(
        "POST",
        OPEN,
        Resp(409, {"code": "BUYER_NOT_CONTACTABLE", "error": "no", "details": {"reason": "BLOCKED"}}),
        Resp(429, {"code": "COLD_CONTACT_LIMIT_REACHED", "error": "limit"}, headers={"Retry-After": "60"}),
    )
    with pytest.raises(ConflictError) as refused:
        await aclient.buyer_interest.open_conversation("cr_1", BUYER)
    assert refused.value.reason == "BLOCKED"
    with pytest.raises(RateLimitedError) as limited:
        await aclient.buyer_interest.open_conversation("cr_1", BUYER)
    assert (limited.value.code, limited.value.retry_after) == ("COLD_CONTACT_LIMIT_REACHED", 60)
    assert len(server.calls("POST", OPEN)) == 2
    with pytest.raises(ValueError, match="limit"):
        await aclient.buyer_interest.list("cr_1", limit=101)


# ── the buyer.interest event ─────────────────────────────────────────────────────────────────────────────

ENVELOPE: dict[str, Any] = {
    "eventId": "evt_bi_1",
    "type": "buyer.interest",
    "schemaVersion": 1,
    "occurredAt": "2026-12-22T09:00:00.000Z",
    "publishedAt": "2026-12-22T09:00:00.000Z",
    "applicationId": "cm0appl1cat10n00000000001",
    "agencyId": "ag_1",
    "creatorId": "cr_1",
    "conversationId": None,
    "correlationId": None,
    "cursor": "c1.a.t",
    "data": {"signal": "content_liked", "contentId": "ct_1", "buyerRef": BUYER},
}


def test_the_event_data_is_typed() -> None:
    event = parse_event(ENVELOPE)
    assert event.is_known_type
    assert event.conversation_id is None
    assert event.buyer_ref == BUYER
    assert event.buyer_interest == {"signal": "content_liked", "contentId": "ct_1", "buyerRef": BUYER}


def test_a_profile_view_has_no_content_and_a_sandbox_event_says_so() -> None:
    data = {"signal": "profile_viewed", "contentId": None, "buyerRef": BUYER, "sandbox": True}
    event = parse_event({**ENVELOPE, "data": data})
    assert event.buyer_interest == {
        "signal": "profile_viewed",
        "contentId": None,
        "buyerRef": BUYER,
        "sandbox": True,
    }


def test_an_unknown_signal_passes_through_and_extra_fields_stay_in_data() -> None:
    data = {"signal": "story_viewed", "contentId": None, "buyerRef": None, "later": 1}
    event = parse_event({**ENVELOPE, "data": data})
    assert event.buyer_interest == {"signal": "story_viewed", "contentId": None, "buyerRef": None}
    assert event.data["later"] == 1


def test_other_events_and_malformed_data_have_no_buyer_interest() -> None:
    assert parse_event({**ENVELOPE, "type": "comment.created"}).buyer_interest is None
    assert parse_event({**ENVELOPE, "data": {"contentId": "ct_1"}}).buyer_interest is None
    assert buyer_interest_of("buyer.interest", {"signal": 7}) is None
    assert buyer_interest_of("subscriber.started", {"signal": "followed"}) is None


def test_subscriber_and_comment_events_carry_the_buyer_ref_without_a_conversation() -> None:
    for event_type in ("subscriber.started", "comment.created"):
        event = parse_event({**ENVELOPE, "type": event_type, "data": {"buyerRef": BUYER}})
        assert (event.conversation_id, event.buyer_ref) == (None, BUYER)


def test_a_buyer_interest_webhook_verifies_and_is_typed() -> None:
    secret = "whsec_" + base64.b64encode(b"synthetic-test-secret-32-bytes!!").decode()
    body = json.dumps(ENVELOPE).encode()
    now = 1_766_394_000
    signed = {
        "webhook-id": "evt_bi_1",
        "webhook-timestamp": str(now),
        "webhook-signature": sign(secret, "evt_bi_1", now, body),
    }
    event = verify_webhook(body, signed, secret, now=now)
    interest = event.buyer_interest
    assert interest is not None
    assert (interest["signal"], interest["contentId"], interest["buyerRef"]) == (
        "content_liked",
        "ct_1",
        BUYER,
    )
