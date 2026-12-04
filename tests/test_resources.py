from __future__ import annotations

import asyncio
import base64
import hashlib
import logging
import re
import time
from collections.abc import Callable
from contextlib import ExitStack
from datetime import UTC, datetime
from typing import Any

import pytest

from conftest import CLIENT_ID, CLIENT_SECRET
from evva_partner import (
    ApprovalRequiredError,
    AsyncEvvaPartnerClient,
    AutomationPausedError,
    ClientSecretBasic,
    ConfigurationError,
    ConflictError,
    ConversationAdvancedError,
    EvvaPartnerClient,
    LeaseHeldError,
    LeaseLostError,
    StaleFencingTokenError,
)
from evva_partner import contract as c
from evva_partner._ops import bulk_item_idempotency_key
from evva_partner.events.model import Event, parse_event
from mock_http import MockServer, Recorded, Resp

ACC = "/partner/v1/accounts/cr_1"
CONV = f"{ACC}/conversations/cv_1"


def paged(pages: dict[str | None, dict[str, Any]], key: str = "cursor") -> Any:
    def respond(req: Recorded) -> Resp:
        return Resp(200, pages[req.query.get(key)])

    return respond


def test_app_and_accounts(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on(
        "GET", c.APP_CAPABILITIES_PATH, Resp(200, {"apiVersion": "v1", "operations": ["messages.send"]})
    )
    server.on("GET", c.ACCOUNTS_PATH, Resp(200, {"items": [{"creatorId": "cr_1"}, {"creatorId": "cr_2"}]}))
    assert client.app.capabilities()["apiVersion"] == "v1"
    assert [a["creatorId"] for a in client.accounts.list()] == ["cr_1", "cr_2"]


def test_conversations_iterate_every_page_with_cursor_and_take(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on(
        "GET",
        f"{ACC}/conversations",
        paged(
            {
                None: {"items": [{"id": "a"}, {"id": "b"}], "nextCursor": "p2"},
                "p2": {"items": [{"id": "c"}], "nextCursor": "p3"},
                "p3": {"items": [{"id": "d"}], "nextCursor": None},
            }
        ),
    )
    ids = [conv["id"] for conv in client.conversations.iter("cr_1", take=2)]
    assert ids == ["a", "b", "c", "d"]
    calls = server.calls("GET", f"{ACC}/conversations")
    assert [r.query for r in calls] == [
        {"take": "2"},
        {"cursor": "p2", "take": "2"},
        {"cursor": "p3", "take": "2"},
    ]


def test_has_more_false_stops_even_with_a_cursor(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on(
        "GET",
        f"{ACC}/conversations",
        Resp(200, {"items": [{"id": "a"}], "nextCursor": "x", "hasMore": False}),
    )
    assert [conv["id"] for conv in client.conversations.iter("cr_1")] == ["a"]


def test_a_cursor_that_does_not_advance_is_an_error(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("GET", f"{ACC}/conversations", Resp(200, {"items": [{"id": "a"}], "nextCursor": "same"}))
    with pytest.raises(Exception, match="did not advance"):
        list(client.conversations.iter("cr_1", cursor="same"))


def test_messages_history_and_forward_pagination(server: MockServer, client: EvvaPartnerClient) -> None:
    """History walks ``listMessages`` back with ``before``; reading forward is ``listMessagesAfter`` —
    ``GET …/messages/after?cursor=``, following each page's ``newer`` until it is null."""
    server.on(
        "GET",
        f"{CONV}/messages",
        paged(
            {
                None: {"messages": [{"id": "m9"}, {"id": "m8"}], "hasMore": True, "nextCursor": "b1"},
                "b1": {"messages": [{"id": "m7"}], "hasMore": False, "nextCursor": None},
            },
            key="before",
        ),
    )
    server.on(
        "GET",
        f"{CONV}/messages/after",
        paged(
            {
                "m5": {"messages": [{"id": "m6"}, {"id": "m7"}], "newer": "a1"},
                "a1": {"messages": [{"id": "m8"}], "newer": None},
            }
        ),
    )
    assert [m["id"] for m in client.messages.iter_history("cr_1", "cv_1")] == ["m9", "m8", "m7"]
    assert [m["id"] for m in client.messages.iter_after("cr_1", "cv_1", cursor="m5", limit=2)] == [
        "m6",
        "m7",
        "m8",
    ]
    forward = server.calls("GET", f"{CONV}/messages/after")
    assert [r.query for r in forward] == [{"cursor": "m5", "limit": "2"}, {"cursor": "a1", "limit": "2"}]
    assert all("after" not in r.query for r in server.calls("GET", f"{CONV}/messages"))


async def test_async_messages_read_forward_with_list_messages_after(
    server: MockServer, aclient: AsyncEvvaPartnerClient
) -> None:
    server.on(
        "GET",
        f"{CONV}/messages/after",
        paged({"c0": {"messages": [{"id": "m1"}], "newer": "c1"}, "c1": {"messages": [], "newer": None}}),
    )
    assert [m["id"] async for m in aclient.messages.iter_after("cr_1", "cv_1", cursor="c0")] == ["m1"]
    assert [r.query["cursor"] for r in server.calls("GET", f"{CONV}/messages/after")] == ["c0", "c1"]


def test_send_text_defaults_to_automated_authorship(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("POST", f"{CONV}/messages", Resp(201, {"message": {"id": "m1", "authorship": "AI_AUTOMATED"}}))
    message = client.messages.send_text(
        "cr_1", "cv_1", "Hello!", expected_last_message_id="m0", fencing_token=7
    )
    assert message["id"] == "m1"
    (call,) = server.calls("POST", f"{CONV}/messages")
    assert call.json == {
        "body": "Hello!",
        "authorship": "AI_AUTOMATED",
        "expectedLastMessageId": "m0",
        "fencingToken": "7",  # the decimal string, whatever form the caller passed
    }
    assert call.header("content-type") == "application/json"


def test_send_media_and_validation(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("POST", f"{CONV}/messages", Resp(201, {"message": {"id": "m2"}}))
    client.messages.send_media("cr_1", "cv_1", ["ma_1", "ma_2"], text="look")
    assert server.calls("POST", f"{CONV}/messages")[0].json == {
        "body": "look",
        "attachments": ["ma_1", "ma_2"],
        "authorship": "AI_AUTOMATED",
    }
    with pytest.raises(ValueError, match="needs text, media"):
        client.messages.send_text("cr_1", "cv_1", "   ")


def test_ids_are_percent_encoded_into_paths(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on(
        "GET",
        "/partner/v1/accounts/a%2Fb/conversations/cv%201/messages/m%3F1/status",
        Resp(200, {"messageId": "m?1"}),
    )
    assert dict(client.messages.status("a/b", "cv 1", "m?1")) == {"messageId": "m?1"}
    with pytest.raises(ValueError, match="non-empty"):
        client.messages.status("", "cv_1", "m1")


def test_a_view_once_send_carries_its_fields_and_the_approval_id(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on("POST", f"{CONV}/messages", Resp(201, {"message": {"id": "m_1"}}))
    client.messages.send_media(
        "cr_1",
        "cv_1",
        ["ma_1"],
        view_once=True,
        expires_at=datetime(2026, 12, 3, 12, 0, tzinfo=UTC),
        approval_id="apr_9",
    )
    (call,) = server.calls("POST", f"{CONV}/messages")
    assert call.json == {
        "authorship": "AI_AUTOMATED",
        "attachments": ["ma_1"],
        "viewOnce": True,
        "expiresAt": "2026-12-03T12:00:00.000Z",
    }
    assert call.header("partner-approval-id") == "apr_9"
    assert c.OPERATION_SPECS_BY_ID["sendMessage"].approval_fields == ("viewOnce", "expiresAt")


def test_paid_message_body_mirrors_the_l1_shape(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on(
        "POST", f"{CONV}/paid-messages", Resp(201, {"message": {"id": "p1", "paid": {"priceMinor": "500"}}})
    )
    client.paid_messages.send(
        "cr_1",
        "cv_1",
        price_minor=500,
        media=["ma_1", {"mediaAssetId": "ma_2", "freeSample": True}],
        text="Exclusive",
        blur_preview=True,
        view_once=True,
        expires_at=datetime(2026, 12, 2, 12, 0, tzinfo=UTC),
    )
    (call,) = server.calls("POST", f"{CONV}/paid-messages")
    assert call.json == {
        "price": {"minor": "500", "currency": "USD"},
        "attachments": [{"mediaAssetId": "ma_1"}, {"mediaAssetId": "ma_2", "freeSample": True}],
        "body": "Exclusive",
        "blurPreview": True,
        "viewOnce": True,
        "expiresAt": "2026-12-02T12:00:00.000Z",
        "authorship": "AI_AUTOMATED",
    }
    assert call.header("idempotency-key")
    # The send declares authorship and coordinates exactly as a plain send.
    client.paid_messages.send(
        "cr_1",
        "cv_1",
        price_minor=500,
        media=["ma_1"],
        authorship="HUMAN_AUTHORED",
        operator_ref="op_7",
        expected_last_message_id="m_9",
        fencing_token=12,
    )
    assert server.calls("POST", f"{CONV}/paid-messages")[1].json == {
        "price": {"minor": "500", "currency": "USD"},
        "attachments": [{"mediaAssetId": "ma_1"}],
        "authorship": "HUMAN_AUTHORED",
        "operatorRef": "op_7",
        "expectedLastMessageId": "m_9",
        "fencingToken": "12",
    }
    with pytest.raises(ValueError, match="operator_ref"):
        client.paid_messages.send(
            "cr_1", "cv_1", price_minor=500, media=["ma_1"], authorship="HUMAN_AUTHORED"
        )
    for bad in (0, -5, "5.00", "05", True):
        with pytest.raises(ValueError, match="price_minor"):
            client.paid_messages.send("cr_1", "cv_1", price_minor=bad, media=["ma_1"])
    with pytest.raises(ValueError, match="at least one media"):
        client.paid_messages.send("cr_1", "cv_1", price_minor=500, media=[])
    with pytest.raises(ValueError, match="currency must be USD"):
        client.paid_messages.send("cr_1", "cv_1", price_minor=500, currency="EUR", media=["ma_1"])


def lease_body(token: str, seconds: float = 30) -> dict[str, Any]:
    expires = datetime.now(UTC).timestamp() + seconds
    return {
        "conversationId": "cv_1",
        "fencingToken": token,
        "expiresAt": datetime.fromtimestamp(expires, UTC).isoformat().replace("+00:00", "Z"),
        "holder": "APPLICATION",
        "heldByYou": True,
        "released": False,
    }


RELEASED = {"conversationId": "cv_1", "released": True}


def test_lease_acquire_renew_release_get_and_handoff_use_the_served_shapes(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on(
        "POST",
        f"{CONV}/lease",
        lambda req: Resp(200, RELEASED if req.json["action"] == "release" else lease_body("3")),
    )
    server.on(
        "GET",
        f"{CONV}/lease",
        Resp(
            200, {"conversationId": "cv_1", "lease": None, "handoff": None, "automation": {"paused": False}}
        ),
    )
    server.on(
        "POST",
        f"{CONV}/handoff",
        Resp(
            200, {"conversationId": "cv_1", "status": "HANDED_TO_HUMAN", "to": "HUMAN", "applicationId": None}
        ),
    )
    lease = client.leases.acquire("cr_1", "cv_1", ttl_seconds=30)
    client.leases.renew("cr_1", "cv_1", fencing_token=lease["fencingToken"], ttl_seconds=30)
    assert client.leases.release("cr_1", "cv_1", fencing_token=lease["fencingToken"]) == RELEASED
    assert client.leases.get("cr_1", "cv_1")["lease"] is None
    assert (
        client.leases.handoff("cr_1", "cv_1", reason="buyer_requested_human", fencing_token="3")["to"]
        == "HUMAN"
    )
    calls = server.calls("POST", f"{CONV}/lease")
    assert [r.json for r in calls] == [
        {"action": "acquire", "ttlSeconds": 30},
        {"action": "renew", "ttlSeconds": 30, "fencingToken": "3"},
        {"action": "release", "fencingToken": "3"},
    ]
    assert calls[0].header("idempotency-key") is None  # an acquire is attempted exactly once
    assert server.calls("POST", f"{CONV}/handoff")[0].json == {
        "reason": "buyer_requested_human",
        "fencingToken": "3",
    }
    with pytest.raises(TypeError):
        client.leases.renew("cr_1", "cv_1")  # type: ignore[call-arg]


@pytest.mark.parametrize("ttl", [14, 301, True])
def test_the_lease_ttl_is_15_to_300_seconds(server: MockServer, client: EvvaPartnerClient, ttl: int) -> None:
    with pytest.raises(ConfigurationError):
        client.leases.acquire("cr_1", "cv_1", ttl_seconds=ttl)
    assert server.calls("POST", f"{CONV}/lease") == []


@pytest.mark.parametrize(
    ("code", "cls"),
    [
        ("AUTOMATION_PAUSED", AutomationPausedError),
        ("LEASE_HELD", LeaseHeldError),
        ("STALE_FENCING_TOKEN", StaleFencingTokenError),
        ("CONVERSATION_ADVANCED", ConversationAdvancedError),
    ],
)
def test_coordination_refusals_are_typed_carry_retry_after_and_are_never_retried(
    server: MockServer, client: EvvaPartnerClient, code: str, cls: type[ConflictError]
) -> None:
    server.on(
        "POST", f"{CONV}/lease", Resp(409, {"code": code, "error": "busy"}, headers={"Retry-After": "300"})
    )
    with pytest.raises(cls) as info, client.leases.hold("cr_1", "cv_1"):
        pytest.fail("the block must not run")
    assert isinstance(info.value, ConflictError)
    assert info.value.retry_after == 300
    assert len(server.calls("POST", f"{CONV}/lease")) == 1


def test_hold_renews_with_the_current_token_and_releases(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    tokens = iter(str(n) for n in range(1, 100))
    server.on(
        "POST",
        f"{CONV}/lease",
        lambda req: Resp(200, RELEASED if req.json["action"] == "release" else lease_body(next(tokens))),
    )
    with client.leases.hold("cr_1", "cv_1", renew_every=0.05) as held:
        first = held.fencing_token
        time.sleep(0.3)
        assert held.fencing_token != first
        assert not held.is_lost
    actions = [r.json["action"] for r in server.calls("POST", f"{CONV}/lease")]
    assert actions[0] == "acquire"
    assert "renew" in actions
    assert actions[-1] == "release"
    assert server.calls("POST", f"{CONV}/lease")[0].json == {"action": "acquire", "ttlSeconds": 60}


def test_a_refused_renewal_loses_the_lease_and_nothing_is_released(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    def respond(req: Recorded) -> Resp:
        if req.json["action"] == "acquire":
            return Resp(200, lease_body("7"))
        if req.json["action"] == "renew":
            return Resp(409, {"code": "STALE_FENCING_TOKEN", "error": "a person took over"})
        return Resp(200, RELEASED)

    server.on("POST", f"{CONV}/lease", respond)
    with client.leases.hold("cr_1", "cv_1", renew_every=0.05) as held:
        assert held.lost.wait(5)
        with pytest.raises(LeaseLostError) as info:
            held.raise_if_lost()
    assert info.value.reason == "STALE_FENCING_TOKEN"
    assert "release" not in [r.json["action"] for r in server.calls("POST", f"{CONV}/lease")]


def test_many_leases_at_once_and_observe_ends_only_the_named_hold(server: MockServer) -> None:
    tokens = {"cv_a": "11", "cv_b": "12", "cv_c": "13"}
    with EvvaPartnerClient(base_url=server.url, auth=ClientSecretBasic(CLIENT_ID, CLIENT_SECRET)) as client:

        def responder(conversation: str, token: str) -> Callable[[Recorded], Resp]:
            def respond(req: Recorded) -> Resp:
                if req.json["action"] == "release":
                    return Resp(200, {"conversationId": conversation, "released": True})
                return Resp(200, {**lease_body(token), "conversationId": conversation})

            return respond

        for conversation, token in tokens.items():
            server.on("POST", f"{ACC}/conversations/{conversation}/lease", responder(conversation, token))
        with ExitStack() as stack:
            holds = {conv: stack.enter_context(client.leases.hold("cr_1", conv)) for conv in tokens}

            def lost(conversation: str, token: str) -> Event:
                return parse_event(
                    {
                        "eventId": f"evt_{conversation}",
                        "type": "lease.lost",
                        "creatorId": "cr_1",
                        "data": {
                            "conversationId": conversation,
                            "fencingToken": token,
                            "reason": "HUMAN_REPLIED",
                        },
                    }
                )

            assert not client.leases.observe(lost("cv_b", "999"))  # an older token: not this hold
            assert client.leases.observe(lost("cv_b", "12"))
            assert [conv for conv, held in holds.items() if held.is_lost] == ["cv_b"]
            assert holds["cv_b"].lost_error is not None
            assert holds["cv_b"].lost_error.reason == "HUMAN_REPLIED"
        released = {
            conv
            for conv in tokens
            if any(
                r.json["action"] == "release"
                for r in server.calls("POST", f"{ACC}/conversations/{conv}/lease")
            )
        }
        assert released == {"cv_a", "cv_c"}  # the lost one is not ours to release


async def test_the_async_hold_renews_and_releases(
    server: MockServer, aclient: AsyncEvvaPartnerClient
) -> None:
    tokens = iter(str(n) for n in range(1, 100))
    server.on(
        "POST",
        f"{CONV}/lease",
        lambda req: Resp(200, RELEASED if req.json["action"] == "release" else lease_body(next(tokens))),
    )
    async with aclient.leases.hold("cr_1", "cv_1", renew_every=0.05) as held:
        first = held.fencing_token
        await asyncio.sleep(0.3)
        assert held.fencing_token != first
    actions = [r.json["action"] for r in server.calls("POST", f"{CONV}/lease")]
    assert actions[0] == "acquire"
    assert "renew" in actions
    assert actions[-1] == "release"


def test_context_subscribers_fan_lists(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("GET", f"{CONV}/context", Resp(200, {"buyer": {"pseudonym": "fan_7f3a"}}))
    server.on(
        "GET",
        f"{ACC}/subscribers",
        paged(
            {
                None: {"items": [{"id": "s1"}], "total": 2, "skip": 0, "take": 1},
                "1": {"items": [{"id": "s2"}], "total": 2, "skip": 1, "take": 1},
            },
            key="skip",
        ),
    )
    server.on("GET", f"{ACC}/fan-lists", Resp(200, {"items": [{"key": "vip"}]}))
    server.on("GET", f"{ACC}/fan-lists/vip", Resp(200, {"items": [{"id": "s1"}], "nextCursor": None}))
    assert client.conversations.context("cr_1", "cv_1")["buyer"]["pseudonym"] == "fan_7f3a"
    assert [s["id"] for s in client.subscribers.iter("cr_1", take=1)] == ["s1", "s2"]
    assert [r.query for r in server.calls("GET", f"{ACC}/subscribers")] == [
        {"take": "1"},
        {"skip": "1", "take": "1"},
    ]
    assert client.subscribers.list("cr_1", skip=1, take=1).total == 2
    assert client.fan_lists.list("cr_1")["items"][0]["key"] == "vip"
    assert client.fan_lists.get("cr_1", "vip", limit=5).items == [{"id": "s1"}]
    assert server.calls("GET", f"{ACC}/fan-lists/vip")[0].query == {"take": "5"}


def test_mass_messages_and_automations(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("POST", f"{ACC}/mass-messages", Resp(201, {"id": "mm1"}))
    server.on("POST", f"{ACC}/mass-messages/mm1/queue", Resp(200, {"status": "QUEUED"}))
    server.on("POST", f"{ACC}/mass-messages/mm1/cancel", Resp(200, {"status": "CANCELLED"}))
    server.on("GET", f"{ACC}/mass-messages", Resp(200, {"items": [{"id": "mm1"}], "nextCursor": None}))
    server.on("PUT", f"{ACC}/message-automations/NEW_SUBSCRIBER", Resp(200, {"trigger": "NEW_SUBSCRIBER"}))
    server.on("DELETE", f"{ACC}/message-automations/NEW_SUBSCRIBER", Resp(204))
    server.on("GET", f"{ACC}/message-automations", Resp(200, {"items": []}))
    server.on("GET", f"{ACC}/ice-breaker", Resp(200, {"enabled": False}))
    server.on("PUT", f"{ACC}/ice-breaker", Resp(200, {"enabled": True}))

    client.mass_messages.create(
        "cr_1",
        text="Sale!",
        media_asset_ids=["ma_1"],
        segment_criteria={"tier": "vip"},
        scheduled_at=datetime(2026, 12, 24, 18, 0, tzinfo=UTC),
    )
    assert server.calls("POST", f"{ACC}/mass-messages")[0].json == {
        "body": "Sale!",
        "attachments": ["ma_1"],
        "segmentCriteria": {"tier": "vip"},
        "scheduledAt": "2026-12-24T18:00:00.000Z",
        "authorship": "AI_AUTOMATED",
    }
    assert client.mass_messages.queue("cr_1", "mm1") == {"status": "QUEUED"}
    client.mass_messages.queue("cr_1", "mm1", authorship="HUMAN_AUTHORED", operator_ref="op_7")
    assert client.mass_messages.cancel("cr_1", "mm1") == {"status": "CANCELLED"}
    assert client.mass_messages.list("cr_1", skip=50, take=25)["items"] == [{"id": "mm1"}]
    assert server.calls("GET", f"{ACC}/mass-messages")[0].query == {"skip": "50", "take": "25"}
    client.automations.put("cr_1", "NEW_SUBSCRIBER", {"enabled": True, "body": "Welcome!"})
    client.automations.put(
        "cr_1", "NEW_SUBSCRIBER", {"body": "Hi", "authorship": "HUMAN_AUTHORED", "operatorRef": "op_1"}
    )
    client.automations.put(
        "cr_1", "NEW_SUBSCRIBER", {"body": "Hi"}, authorship="AI_DRAFTED_HUMAN_SENT", operator_ref="op_2"
    )
    with pytest.raises(ValueError, match="operator_ref"):
        client.automations.put("cr_1", "NEW_SUBSCRIBER", {"body": "Hi"}, authorship="HUMAN_AUTHORED")
    assert [r.json for r in server.calls("PUT", f"{ACC}/message-automations/NEW_SUBSCRIBER")] == [
        {"enabled": True, "body": "Welcome!", "authorship": "AI_AUTOMATED"},
        {"body": "Hi", "authorship": "HUMAN_AUTHORED", "operatorRef": "op_1"},
        {"body": "Hi", "authorship": "AI_DRAFTED_HUMAN_SENT", "operatorRef": "op_2"},
    ]
    client.automations.delete("cr_1", "NEW_SUBSCRIBER")
    assert client.automations.list("cr_1") == {"items": []}
    assert client.automations.get_ice_breaker("cr_1") == {"enabled": False}
    client.automations.put_ice_breaker("cr_1", {"enabled": True, "body": "Hey"})
    assert server.calls("PUT", f"{ACC}/ice-breaker")[0].json == {
        "enabled": True,
        "body": "Hey",
        "authorship": "AI_AUTOMATED",
    }
    history = {"rule": {"id": "r1", "trigger": "NEW_SUBSCRIBER"}, "sends": []}
    server.on("GET", f"{ACC}/message-automations/NEW_SUBSCRIBER/history", Resp(200, history))
    assert dict(client.automations.history("cr_1", "NEW_SUBSCRIBER")) == history  # one document, no paging
    assert server.calls("GET", f"{ACC}/message-automations/NEW_SUBSCRIBER/history")[0].query == {}
    # getMessageAutomation — the TypeScript and Go SDKs call it too.
    server.on("GET", f"{ACC}/message-automations/NEW_SUBSCRIBER", Resp(200, {"trigger": "NEW_SUBSCRIBER"}))
    assert client.automations.get("cr_1", "NEW_SUBSCRIBER") == {"trigger": "NEW_SUBSCRIBER"}
    assert not server.calls("GET", f"{ACC}/message-automations/NEW_SUBSCRIBER")[0].header("idempotency-key")
    # Idempotency-Key exactly where the API description declares it (the parity rule); without it a call is
    # attempted once.
    for op_id, method, path in [
        ("upsertMessageAutomation", "PUT", f"{ACC}/message-automations/NEW_SUBSCRIBER"),
        ("upsertIceBreaker", "PUT", f"{ACC}/ice-breaker"),
        ("queueMassMessage", "POST", f"{ACC}/mass-messages/mm1/queue"),
        ("deleteMessageAutomation", "DELETE", f"{ACC}/message-automations/NEW_SUBSCRIBER"),
    ]:
        declared = c.OPERATION_SPECS_BY_ID[op_id].idempotency is not None
        assert bool(server.calls(method, path)[0].header("idempotency-key")) == declared, op_id
    # Queueing declares who presses send.
    queued = server.calls("POST", f"{ACC}/mass-messages/mm1/queue")
    assert [q.json for q in queued] == [
        {"authorship": "AI_AUTOMATED"},
        {"authorship": "HUMAN_AUTHORED", "operatorRef": "op_7"},
    ]


def test_media_listing_and_fetch_grant(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on(
        "GET",
        f"{ACC}/media/assets",
        paged(
            {
                None: {"items": [{"id": "ma_1"}], "total": 2, "skip": 0, "take": 1},
                "1": {"items": [{"id": "ma_2"}], "total": 2, "skip": 1, "take": 1},
            },
            key="skip",
        ),
    )
    grant_url = "/partner/v1/accounts/cr_1/media/assets/ma_1/bytes?grant=g.abc.sig"
    server.on(
        "POST",
        f"{ACC}/media/assets/ma_1/fetch-grant",
        Resp(200, {"mediaAssetId": "ma_1", "role": "preview", "url": grant_url, "expiresAt": "t"}),
    )
    server.on(
        "GET",
        f"{ACC}/media/assets/ma_1/bytes",
        Resp(200, body=b"\x89PNG", headers={"Content-Type": "image/png"}),
    )
    assets = client.media.iter_assets("cr_1", library="public", take=1, kind="image")
    assert [a["id"] for a in assets] == ["ma_1", "ma_2"]
    # listMediaAssets is offset-paged (skip + take); no cursor is ever sent.
    assert [r.query for r in server.calls("GET", f"{ACC}/media/assets")] == [
        {"library": "public", "take": "1", "kind": "image"},
        {"library": "public", "skip": "1", "take": "1", "kind": "image"},
    ]
    assert client.media.fetch_grant("cr_1", "ma_1", role="preview")["url"] == grant_url
    assert server.calls("POST", f"{ACC}/media/assets/ma_1/fetch-grant")[0].json == {"role": "preview"}
    assert client.media.download("cr_1", "ma_1", role="preview") == b"\x89PNG"
    fetched = server.calls("GET", f"{ACC}/media/assets/ma_1/bytes")[0]
    assert fetched.query == {"grant": "g.abc.sig"}
    assert fetched.header("authorization") is not None  # redeemed with the same credential


def test_events_list_and_checkpoint_and_bulk(server: MockServer, client: EvvaPartnerClient) -> None:
    # The served E2 shapes (eventsRouter.ts): {items, nextCursor, hasMore}; the lease GET; the commit with the
    # token.
    server.on(
        "GET", c.EVENTS_PATH, Resp(200, {"items": [{"eventId": "e1"}], "nextCursor": "c1", "hasMore": False})
    )
    server.on("POST", c.EVENTS_CHECKPOINTS_PATH, Resp(200, {"consumer": "workers", "leaseExpiresAt": "t"}))
    server.on("POST", c.BULK_MESSAGES_PATH, Resp(207, {"results": [{"status": 201}]}))
    page = client.events.list(after="c0", limit=50)
    assert page.items == [{"eventId": "e1"}]
    assert page.next_cursor == "c1"
    assert server.calls("GET", c.EVENTS_PATH)[0].query == {"after": "c0", "limit": "50"}
    lease = {
        "consumer": "workers",
        "cursor": "c0",
        "fencingToken": "7",
        "leaseExpiresAt": "t",
        "partitions": [0, 1],
    }
    server.on("GET", c.EVENTS_CHECKPOINTS_PATH, Resp(200, lease))
    assert client.events.get_checkpoint("workers", partitions=[0, 1]) == lease
    assert server.calls("GET", c.EVENTS_CHECKPOINTS_PATH)[0].query == {
        "consumer": "workers",
        "partitions": "0,1",
    }
    client.events.get_checkpoint("workers", fencing_token="7")
    assert server.calls("GET", c.EVENTS_CHECKPOINTS_PATH)[1].query == {
        "consumer": "workers",
        "fencingToken": "7",
    }
    client.events.save_checkpoint("workers", "c1", fencing_token=7)
    assert server.calls("POST", c.EVENTS_CHECKPOINTS_PATH)[0].json == {
        "consumer": "workers",
        "cursor": "c1",
        "fencingToken": "7",
    }
    with pytest.raises(ValueError, match="fencing_token"):
        client.events.save_checkpoint("workers", "c1", fencing_token="07")
    # A4: wire items only (no per-item key or condition), ONE batch Idempotency-Key, 207 per-item results.
    server.on("POST", c.BULK_MESSAGES_PATH, Resp(207, {"items": [{"index": 0, "status": 201}]}))
    result = client.bulk.send_messages(
        [
            {
                "creatorId": "cr_1",
                "conversationId": "cv_1",
                "body": "hi",
                "idempotencyKey": "x",
                "attachments": ["ma_1"],
            }
        ],
        idempotency_key="batch_1",
    )
    assert result["items"][0]["status"] == 201
    (call,) = server.calls("POST", c.BULK_MESSAGES_PATH)
    assert call.json == {
        "items": [
            {
                "creatorId": "cr_1",
                "conversationId": "cv_1",
                "body": "hi",
                "attachments": ["ma_1"],
                "authorship": "AI_AUTOMATED",
            }
        ]
    }
    assert call.header("idempotency-key") == "batch_1"
    digest = hashlib.sha256(b"evva.bulk.messages.v1:batch_1:0").digest()
    expected = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    assert bulk_item_idempotency_key("batch_1", 0) == expected
    assert len(expected) == 43
    with pytest.raises(ValueError, match="at most 100"):
        client.bulk.send_messages([{"creatorId": "c", "conversationId": "v", "body": "x"}] * 101)
    with pytest.raises(ValueError, match="body"):
        client.bulk.send_messages([{"creatorId": "c", "conversationId": "v"}])


def test_a_deprecated_operation_warns_once(
    server: MockServer, client: EvvaPartnerClient, caplog: pytest.LogCaptureFixture
) -> None:
    server.on(
        "GET",
        c.ACCOUNTS_PATH,
        Resp(
            200,
            {"items": []},
            headers={"Deprecation": "@1767225600", "Sunset": "Wed, 01 Jul 2027 00:00:00 GMT"},
        ),
    )
    with caplog.at_level(logging.WARNING, logger="evva_partner"):
        client.accounts.list()
        client.accounts.list()
    warnings = [r for r in caplog.records if "deprecated" in r.getMessage()]
    assert len(warnings) == 1
    assert "Sunset: Wed, 01 Jul 2027" in warnings[0].getMessage()


async def test_async_resources_and_async_pagination(
    server: MockServer, aclient: AsyncEvvaPartnerClient
) -> None:
    server.on(
        "GET",
        f"{ACC}/conversations",
        paged(
            {
                None: {"items": [{"id": "a"}], "nextCursor": "p2"},
                "p2": {"items": [{"id": "b"}], "nextCursor": None},
            }
        ),
    )
    server.on("POST", f"{CONV}/messages", Resp(201, {"message": {"id": "m1"}}))
    server.on("POST", f"{CONV}/lease", Resp(200, {"fencingToken": "9"}))
    ids = [conv["id"] async for conv in aclient.conversations.iter("cr_1")]
    assert ids == ["a", "b"]
    pages = [page.items async for page in aclient.conversations.iter("cr_1").pages()]
    assert pages == [[{"id": "a"}], [{"id": "b"}]]
    assert dict(await aclient.messages.send_text("cr_1", "cv_1", "hi")) == {"id": "m1"}
    assert (await aclient.leases.acquire("cr_1", "cv_1"))["fencingToken"] == "9"
    assert aclient.realtime_url == server.url.replace("http://", "ws://") + "/realtime"


def test_mark_read_is_the_served_application_operation(server: MockServer, client: EvvaPartnerClient) -> None:
    """markConversationRead is an application operation; the TypeScript and Go SDKs call it the same way."""
    server.on("POST", f"{CONV}/read", Resp(200, {"id": "cv_1", "lastMessageAt": None, "unreadCount": 0}))
    assert client.conversations.mark_read("cr_1", "cv_1")["unreadCount"] == 0
    (call,) = server.calls("POST", f"{CONV}/read")
    # Parity (TypeScript reference): no request body and no Idempotency-Key — openapi declares neither.
    assert call.body == b""
    assert call.header("idempotency-key") is None


def test_approval_required_is_raised_and_the_resend_carries_the_approval_id(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    """A 202 APPROVAL_REQUIRED did nothing; the same call is re-sent with the approval id."""
    server.on(
        "POST",
        f"{CONV}/paid-messages",
        Resp(202, {"code": "APPROVAL_REQUIRED", "error": "over the agency limit", "approvalId": "apr_1"}),
        Resp(201, {"message": {"id": "m_1"}}),
    )
    with pytest.raises(ApprovalRequiredError) as info:
        client.paid_messages.send("cr_1", "cv_1", price_minor=500, media=["ma_1"])
    assert info.value.approval_id == "apr_1"
    assert info.value.status == 202
    assert len(server.calls("POST", f"{CONV}/paid-messages")) == 1  # a 202 is never retried
    # The SDK generated the key; the error exposes it, so the approved re-send can reuse it.
    generated = server.calls("POST", f"{CONV}/paid-messages")[0].header("idempotency-key")
    assert generated
    assert info.value.idempotency_key == generated
    sent = client.paid_messages.send(
        "cr_1",
        "cv_1",
        price_minor=500,
        media=["ma_1"],
        approval_id="apr_1",
        idempotency_key=info.value.idempotency_key,
    )
    assert sent["id"] == "m_1"
    resent = server.calls("POST", f"{CONV}/paid-messages")[1]
    assert resent.header("partner-approval-id") == "apr_1"
    assert resent.header("idempotency-key") == generated


def test_a_202_without_approval_required_is_an_ordinary_success(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on("POST", f"{ACC}/mass-messages/mm1/queue", Resp(202, {"status": "QUEUED"}))
    assert client.mass_messages.queue("cr_1", "mm1") == {"status": "QUEUED"}


def test_content_and_profile_hit_their_routes(server: MockServer, client: EvvaPartnerClient) -> None:
    """Content in all four SDKs (not yet served to applications), as in TS and Go."""
    for method, path in [
        ("GET", f"{ACC}/content"),
        ("POST", f"{ACC}/content"),
        ("PATCH", f"{ACC}/content/ct_1"),
        ("PUT", f"{ACC}/content/ct_1/attachments/ma_1"),
        ("GET", f"{ACC}/profile"),
        ("PATCH", f"{ACC}/profile"),
    ]:
        server.on(method, path, Resp(200, {"ok": True}))
    client.content.list("cr_1", skip=0, take=20, status="SCHEDULED")
    client.content.create("cr_1", {"body": "hello"})
    client.content.update("cr_1", "ct_1", {"body": "hi"})
    client.content.attach_media("cr_1", "ct_1", "ma_1")
    client.profile.get("cr_1")
    client.profile.update("cr_1", {"bio": "x"})
    listed = server.calls("GET", f"{ACC}/content")[0].query
    assert listed == {"skip": "0", "take": "20", "status": "SCHEDULED"}
    for op_id, method, path in [
        ("createContent", "POST", f"{ACC}/content"),
        ("updateContent", "PATCH", f"{ACC}/content/ct_1"),
        ("updateAccountProfile", "PATCH", f"{ACC}/profile"),
    ]:
        declared = c.OPERATION_SPECS_BY_ID[op_id].idempotency is not None
        assert bool(server.calls(method, path)[0].header("idempotency-key")) == declared, op_id
    # attachContentMedia declares no Idempotency-Key and no body: attempted once, sent bare.
    attach = server.calls("PUT", f"{ACC}/content/ct_1/attachments/ma_1")[0]
    assert attach.header("idempotency-key") is None
    assert attach.body == b""


def test_served_quotes_and_message_paging(server: MockServer, client: EvvaPartnerClient) -> None:
    """Paid-message quotes post the SendPaidMessageRequest body; history pages with ``take``."""
    server.on("POST", f"{CONV}/paid-messages/quote", Resp(200, {"quote": {"priceMinor": "500"}}))
    server.on("POST", f"{ACC}/paid-messages/quote", Resp(200, {"quote": {"priceMinor": "500"}}))
    server.on("GET", f"{CONV}/messages", Resp(200, {"messages": [], "hasMore": False}))
    assert client.paid_messages.quote("cr_1", "cv_1", price_minor=500, media=["ma_1"])["quote"]
    client.paid_messages.quote_creator_price("cr_1", price_minor=500, media=["ma_1"])
    client.messages.list("cr_1", "cv_1", before="m9", limit=30)
    body = {"price": {"minor": "500", "currency": "USD"}, "attachments": [{"mediaAssetId": "ma_1"}]}
    assert server.calls("POST", f"{CONV}/paid-messages/quote")[0].json == body
    assert server.calls("POST", f"{ACC}/paid-messages/quote")[0].json == body
    assert server.calls("GET", f"{CONV}/messages")[0].query == {"before": "m9", "take": "30"}


def test_every_fenced_write_under_a_held_lease_carries_its_current_token(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    """Under a lease every send, paid send, AI fan-reply send, bulk item, edit, retract, reaction, pin and
    unpin in that conversation carries the lease's CURRENT fencing token — attached for the caller, through
    the helpers and ``client.operations`` alike — and a lost lease refuses each of them locally instead of
    sending it without a token."""

    def lease(req: Recorded) -> Resp:
        return Resp(200, RELEASED if req.json["action"] == "release" else lease_body("7"))

    fenced = {
        "sendMessage",
        "sendPaidMessage",
        "sendAiFanReply",
        "bulkSendMessages",
        "editMessage",
        "retractMessage",
        "toggleMessageReaction",
        "pinMessage",
        "unpinMessage",
    }
    assert fenced == c.LEASE_FENCED_OPERATIONS
    server.on("POST", f"{CONV}/lease", lease)
    server.on("POST", f"{CONV}/messages", Resp(201, {"message": {"id": "m_1"}}))
    server.on("POST", f"{CONV}/paid-messages", Resp(201, {"message": {"id": "p_1"}}))
    server.on("POST", f"{ACC}/ai/fan-replies/sends", Resp(201, {"messageRef": "m_3"}))
    server.on("POST", c.BULK_MESSAGES_PATH, Resp(207, {"items": [{"index": 0, "status": 201}]}))
    server.on("PATCH", f"{CONV}/messages/m_1", Resp(200, {"revision": 2}))
    server.on("DELETE", f"{CONV}/messages/m_1", Resp(204))
    server.on("POST", f"{CONV}/messages/m_1/reactions", Resp(200, {"reaction": {"kind": "heart"}}))
    server.on("PUT", f"{CONV}/pin", Resp(204))
    server.on("DELETE", f"{CONV}/pin", Resp(204))
    bulk = [
        {"creatorId": "cr_1", "conversationId": "cv_1", "body": "held"},
        {"creatorId": "cr_1", "conversationId": "cv_other", "body": "not held"},
    ]

    def write_everything() -> None:
        client.messages.send_text("cr_1", "cv_1", "text")
        client.messages.send_media("cr_1", "cv_1", ["ma_1"])
        client.operations.send_message("cr_1", "cv_1", {"body": "raw", "authorship": "AI_AUTOMATED"})
        client.paid_messages.send("cr_1", "cv_1", price_minor=500, media=["ma_1"])
        client.operations.send_ai_fan_reply("cr_1", {"conversationRef": "cv_1", "body": "approved"})
        client.bulk.send_messages(bulk)
        client.messages.edit("cr_1", "cv_1", "m_1", body="fixed", expected_revision=1)
        client.messages.retract("cr_1", "cv_1", "m_1")
        client.operations.toggle_message_reaction("cr_1", "cv_1", "m_1", {"kind": "heart"})
        client.operations.pin_message("cr_1", "cv_1", {"messageRef": "m_1"})
        client.operations.unpin_message("cr_1", "cv_1")

    write_everything()  # no lease: no token anywhere
    with client.leases.hold("cr_1", "cv_1") as held:
        write_everything()
        client.messages.send_text("cr_1", "cv_1", "explicit", fencing_token=8)  # the caller's own token wins
        assert client.leases.token_for("cr_1", "cv_1") == "7"
        assert client.leases.token_for("cr_1", "cv_other") is None
        held.lose(LeaseLostError("cv_1", "TAKEN_OVER"))
        counts = len(server.requests)
        for write in (
            lambda: client.messages.send_text("cr_1", "cv_1", "never sent without a token"),
            lambda: client.paid_messages.send("cr_1", "cv_1", price_minor=500, media=["ma_1"]),
            lambda: client.operations.send_ai_fan_reply("cr_1", {"conversationRef": "cv_1", "body": "x"}),
            lambda: client.bulk.send_messages(bulk),
            lambda: client.messages.edit("cr_1", "cv_1", "m_1", body="x", expected_revision=2),
            lambda: client.messages.retract("cr_1", "cv_1", "m_1"),
            lambda: client.operations.toggle_message_reaction("cr_1", "cv_1", "m_1", {"kind": "x"}),
            lambda: client.operations.pin_message("cr_1", "cv_1", {"messageRef": "m_1"}),
            lambda: client.operations.unpin_message("cr_1", "cv_1"),
        ):
            with pytest.raises(LeaseLostError):
                write()
        assert len(server.requests) == counts  # nothing went out
    write_everything()  # after the hold: no token again

    sends = [r.json for r in server.calls("POST", f"{CONV}/messages")]
    assert [s.get("fencingToken") for s in sends] == [None] * 3 + ["7"] * 3 + ["8"] + [None] * 3
    paid = [r.json.get("fencingToken") for r in server.calls("POST", f"{CONV}/paid-messages")]
    assert paid == [None, "7", None]
    ai = [r.json.get("fencingToken") for r in server.calls("POST", f"{ACC}/ai/fan-replies/sends")]
    assert ai == [None, "7", None]
    batches = server.calls("POST", c.BULK_MESSAGES_PATH)
    items = [[i.get("fencingToken") for i in r.json["items"]] for r in batches]
    assert items == [[None, None], ["7", None], [None, None]]
    edits = server.calls("PATCH", f"{CONV}/messages/m_1")
    assert edits[1].json == {"body": "fixed", "expectedRevision": 1, "fencingToken": "7"}
    assert [e.json.get("fencingToken") for e in edits] == [None, "7", None]
    retracts = server.calls("DELETE", f"{CONV}/messages/m_1")
    assert [r.query for r in retracts] == [{}, {"fencingToken": "7"}, {}]
    reactions = server.calls("POST", f"{CONV}/messages/m_1/reactions")
    assert [r.json.get("fencingToken") for r in reactions] == [None, "7", None]
    pins = server.calls("PUT", f"{CONV}/pin")
    assert pins[1].json == {"messageRef": "m_1", "fencingToken": "7"}
    assert [p.json.get("fencingToken") for p in pins] == [None, "7", None]
    unpins = server.calls("DELETE", f"{CONV}/pin")
    assert [u.query for u in unpins] == [{}, {"fencingToken": "7"}, {}]


async def test_async_fenced_writes_under_a_held_lease_carry_its_token(
    server: MockServer, aclient: AsyncEvvaPartnerClient
) -> None:
    server.on(
        "POST",
        f"{CONV}/lease",
        lambda req: Resp(200, RELEASED if req.json["action"] == "release" else lease_body("9")),
    )
    server.on("POST", f"{CONV}/messages", Resp(201, {"message": {"id": "m_2"}}))
    server.on("POST", f"{CONV}/paid-messages", Resp(201, {"message": {"id": "p_2"}}))
    server.on("POST", c.BULK_MESSAGES_PATH, Resp(207, {"items": [{"index": 0, "status": 201}]}))
    server.on("PATCH", f"{CONV}/messages/m_2", Resp(200, {"revision": 2}))
    server.on("DELETE", f"{CONV}/messages/m_2", Resp(204))
    async with aclient.leases.hold("cr_1", "cv_1") as held:
        await aclient.messages.send_text("cr_1", "cv_1", "under the lease")
        await aclient.paid_messages.send("cr_1", "cv_1", price_minor=500, media=["ma_1"])
        await aclient.bulk.send_messages([{"creatorId": "cr_1", "conversationId": "cv_1", "body": "b"}])
        await aclient.messages.edit("cr_1", "cv_1", "m_2", body="fixed", expected_revision=1)
        await aclient.messages.retract("cr_1", "cv_1", "m_2")
        held.lose(LeaseLostError("cv_1", "TAKEN_OVER"))
        with pytest.raises(LeaseLostError):
            await aclient.messages.retract("cr_1", "cv_1", "m_2")
    assert server.calls("POST", f"{CONV}/messages")[0].json["fencingToken"] == "9"
    assert server.calls("POST", f"{CONV}/paid-messages")[0].json["fencingToken"] == "9"
    assert server.calls("POST", c.BULK_MESSAGES_PATH)[0].json["items"][0]["fencingToken"] == "9"
    assert server.calls("PATCH", f"{CONV}/messages/m_2")[0].json["fencingToken"] == "9"
    (retract,) = server.calls("DELETE", f"{CONV}/messages/m_2")
    assert retract.query == {"fencingToken": "9"}


@pytest.mark.parametrize("code", ["STALE_FENCING_TOKEN", "LEASE_HELD"])
def test_a_write_refused_stale_or_held_loses_the_hold_refuses_later_writes_and_releases_nothing(
    server: MockServer, client: EvvaPartnerClient, code: str
) -> None:
    """A fenced write under a held lease answered ``409 STALE_FENCING_TOKEN`` / ``LEASE_HELD``
    marks the hold LOST — the refusal is raised as it is, every later write under that hold is refused
    locally (``LeaseLostError``, nothing sent) and leaving the block sends no release."""
    server.on(
        "POST",
        f"{CONV}/lease",
        lambda req: Resp(200, RELEASED if req.json["action"] == "release" else lease_body("7")),
    )
    server.on("POST", f"{CONV}/messages", Resp(409, {"code": code, "error": "the lease moved on"}))
    with client.leases.hold("cr_1", "cv_1") as held:
        with pytest.raises(ConflictError) as info:
            client.messages.send_text("cr_1", "cv_1", "too late")
        assert info.value.code == code
        assert held.is_lost
        assert held.lost_error is not None
        assert held.lost_error.reason == code
        sent = len(server.requests)
        for write in (
            lambda: client.messages.send_text("cr_1", "cv_1", "refused locally"),
            lambda: client.operations.retract_message("cr_1", "cv_1", "m_1"),
            lambda: client.operations.unpin_message("cr_1", "cv_1"),
        ):
            with pytest.raises(LeaseLostError) as lost:
                write()
            assert lost.value.reason == code
        assert len(server.requests) == sent  # nothing went out
    assert [r.json["action"] for r in server.calls("POST", f"{CONV}/lease")] == ["acquire"]
    assert len(server.calls("POST", f"{CONV}/messages")) == 1  # a 409 is not retried
    sent_token = server.calls("POST", f"{CONV}/messages")[0].json["fencingToken"]
    assert sent_token == "7"


def test_other_refusals_and_foreign_tokens_keep_the_hold(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    """Only STALE_FENCING_TOKEN / LEASE_HELD on the hold's OWN token end it: an AUTOMATION_PAUSED /
    CONVERSATION_ADVANCED refusal, or a refusal of a write the caller sent under another token (tokens are
    compared for equality only), leaves the hold live and its release is sent."""
    server.on(
        "POST",
        f"{CONV}/lease",
        lambda req: Resp(200, RELEASED if req.json["action"] == "release" else lease_body("7")),
    )
    server.on(
        "POST",
        f"{CONV}/messages",
        Resp(409, {"code": "AUTOMATION_PAUSED", "error": "a person replied"}, headers={"Retry-After": "300"}),
        Resp(409, {"code": "CONVERSATION_ADVANCED", "error": "moved on"}),
        Resp(409, {"code": "STALE_FENCING_TOKEN", "error": "not yours"}),
        Resp(201, {"message": {"id": "m_9"}}),
    )
    with client.leases.hold("cr_1", "cv_1") as held:
        with pytest.raises(AutomationPausedError) as paused:
            client.messages.send_text("cr_1", "cv_1", "refused, hold kept")
        assert paused.value.retry_after == 300  # typed, with the pause window
        assert not held.is_lost
        with pytest.raises(ConversationAdvancedError):
            client.messages.send_text("cr_1", "cv_1", "refused, hold kept")
        with pytest.raises(ConflictError):
            client.messages.send_text("cr_1", "cv_1", "another token", fencing_token="70")
        assert not held.is_lost
        client.messages.send_text("cr_1", "cv_1", "still under the lease")
    assert [r.json["action"] for r in server.calls("POST", f"{CONV}/lease")] == ["acquire", "release"]


def test_a_bulk_item_refused_stale_loses_only_that_items_hold(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    """The bulk send is one of the fenced lease writes: an item answered STALE_FENCING_TOKEN / LEASE_HELD (in
    the 207 result, not an exception) ends the hold whose token that item carried; the other holds stay."""
    other = f"{ACC}/conversations/cv_2"

    def lease_route(token: str) -> Callable[[Recorded], Resp]:
        def respond(req: Recorded) -> Resp:
            return Resp(200, RELEASED if req.json["action"] == "release" else lease_body(token))

        return respond

    server.on("POST", f"{CONV}/lease", lease_route("7"))
    server.on("POST", f"{other}/lease", lease_route("8"))
    server.on(
        "POST",
        c.BULK_MESSAGES_PATH,
        Resp(
            207,
            {
                "items": [
                    {"index": 0, "status": 409, "error": {"code": "LEASE_HELD", "error": "staff took over"}},
                    {"index": 1, "status": 201, "message": {"id": "m_2"}},
                ]
            },
        ),
    )
    with client.leases.hold("cr_1", "cv_1") as first, client.leases.hold("cr_1", "cv_2") as second:
        result = client.bulk.send_messages(
            [
                {"creatorId": "cr_1", "conversationId": "cv_1", "body": "a"},
                {"creatorId": "cr_1", "conversationId": "cv_2", "body": "b"},
            ]
        )
        assert result["items"][0]["error"]["code"] == "LEASE_HELD"
        assert first.is_lost
        assert not second.is_lost
        with pytest.raises(LeaseLostError):
            client.messages.send_text("cr_1", "cv_1", "refused locally")
        assert client.leases.token_for("cr_1", "cv_2") == "8"
    assert [r.json["action"] for r in server.calls("POST", f"{CONV}/lease")] == ["acquire"]
    assert [r.json["action"] for r in server.calls("POST", f"{other}/lease")] == ["acquire", "release"]


async def test_async_a_write_refused_stale_loses_the_hold(
    server: MockServer, aclient: AsyncEvvaPartnerClient
) -> None:
    server.on(
        "POST",
        f"{CONV}/lease",
        lambda req: Resp(200, RELEASED if req.json["action"] == "release" else lease_body("9")),
    )
    server.on("PATCH", f"{CONV}/messages/m_2", Resp(409, {"code": "STALE_FENCING_TOKEN", "error": "gone"}))
    async with aclient.leases.hold("cr_1", "cv_1") as held:
        with pytest.raises(ConflictError):
            await aclient.messages.edit("cr_1", "cv_1", "m_2", body="x", expected_revision=1)
        assert held.is_lost
        sent = len(server.requests)
        with pytest.raises(LeaseLostError):
            await aclient.messages.send_text("cr_1", "cv_1", "refused locally")
        assert len(server.requests) == sent
    assert [r.json["action"] for r in server.calls("POST", f"{CONV}/lease")] == ["acquire"]


def declared_query(method: str, path: str) -> set[str]:
    """The query parameters the public spec declares for the operation a recorded request hit."""
    matches = []
    for spec in c.OPERATION_SPECS_BY_ID.values():
        pattern = "^" + re.sub(r"\\\{[^}]+\\\}", "[^/]+", re.escape(spec.path)) + "$"
        if spec.method == method and re.match(pattern, path):
            matches.append(spec)
    assert matches, f"no operation for {method} {path}"
    spec = min(matches, key=lambda m: m.path.count("{"))  # a literal segment beats a placeholder
    return {p.name for p in spec.params if p.location == "query"}


def test_helpers_send_only_the_query_parameters_the_spec_declares(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    """Every hand-written list / iterate helper, called with all of its options, sends only query parameters
    the public spec declares for its operation — skip/take lists never get a cursor."""
    empty_offset = Resp(200, {"items": [], "total": 0, "skip": 0, "take": 1})
    empty_cursor = Resp(200, {"items": [], "nextCursor": None})
    server.on("GET", f"{ACC}/conversations", empty_cursor)
    server.on("GET", f"{CONV}/messages", Resp(200, {"messages": [], "nextCursor": None}))
    server.on("GET", f"{CONV}/messages/after", Resp(200, {"messages": [], "newer": None}))
    server.on("GET", f"{ACC}/subscribers", empty_offset)
    server.on("GET", f"{ACC}/fan-lists/vip", empty_cursor)
    server.on("GET", f"{ACC}/media/assets", empty_offset)
    server.on("GET", f"{ACC}/content", empty_offset)
    server.on("GET", f"{ACC}/mass-messages", empty_offset)
    server.on("GET", c.EVENTS_PATH, Resp(200, {"items": [], "nextCursor": None, "hasMore": False}))
    client.conversations.list("cr_1", cursor="k", take=5)
    list(client.conversations.iter("cr_1", take=5, cursor="k"))
    client.messages.list("cr_1", "cv_1", before="m9", limit=5)
    list(client.messages.iter_history("cr_1", "cv_1", before="m9", limit=5))
    list(client.messages.iter_after("cr_1", "cv_1", cursor="m1", limit=5))
    client.subscribers.list("cr_1", skip=2, take=5)
    list(client.subscribers.iter("cr_1", skip=2, take=5))
    client.fan_lists.get("cr_1", "vip", cursor="k", limit=5)
    client.media.list_assets("cr_1", skip=2, take=5, library="private", kind="video")
    list(client.media.iter_assets("cr_1", skip=2, take=5, library="private", kind="video"))
    client.content.list("cr_1", skip=2, take=5, status="PUBLISHED")
    client.mass_messages.list("cr_1", skip=2, take=5)
    client.events.list(after="c1", limit=5)
    recorded = [r for r in server.requests if r.path != c.TOKEN_PATH]
    assert len(recorded) == 13
    for r in recorded:
        undeclared = set(r.query) - declared_query(r.method, r.path)
        assert not undeclared, f"{r.method} {r.path} sent {sorted(undeclared)}"
