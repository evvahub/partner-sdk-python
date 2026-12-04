"""The authorship declaration, the message status words and the buyer pseudonyms in the typed models."""

from __future__ import annotations

import pytest

from evva_partner import (
    AsyncEvvaPartnerClient,
    EvvaPartnerClient,
    is_buyer_ref,
    message_status_of,
    models,
    parse_event,
    status_of_event,
)
from evva_partner import contract as c
from mock_http import MockServer, Resp

CONV = "/partner/v1/accounts/cr_1/conversations/cv_1"
MESSAGE = {"message": {"id": "m_1", "senderRole": "CREATOR", "receipt": "sent", "paid": None}}


def test_an_operator_authored_send_names_the_operator(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("POST", f"{CONV}/messages", Resp(201, MESSAGE))
    client.messages.send_text(
        "cr_1", "cv_1", "Hi from Anna", authorship="HUMAN_AUTHORED", operator_ref="crm-op-17"
    )
    client.messages.send_text(
        "cr_1",
        "cv_1",
        "drafted",
        authorship="AI_DRAFTED_HUMAN_SENT",
        operator_ref="crm op/17",
        reply_to_message_ref="m_0",
    )
    client.messages.send_text("cr_1", "cv_1", "auto")
    first, second, third = (r.json for r in server.calls("POST", f"{CONV}/messages"))
    assert first == {"authorship": "HUMAN_AUTHORED", "operatorRef": "crm-op-17", "body": "Hi from Anna"}
    assert second["operatorRef"] == "crm op/17"
    assert second["replyToMessageRef"] == "m_0"
    assert third == {"authorship": "AI_AUTOMATED", "body": "auto"}


@pytest.mark.parametrize(
    ("authorship", "operator_ref", "match"),
    [
        ("HUMAN_AUTHORED", None, "needs operator_ref"),
        ("AI_DRAFTED_HUMAN_SENT", "", "needs operator_ref"),
        ("AI_AUTOMATED", "crm-op-1", "operator_ref goes with"),
        ("AI_GENERATED_APPROVED", None, "authorship must be one of"),  # never declarable by an application
        ("HUMAN_AUTHORED", " padded", "printable ASCII"),
        ("HUMAN_AUTHORED", "x" * 65, "printable ASCII"),
        ("HUMAN_AUTHORED", "tab\there", "printable ASCII"),
    ],
)
def test_an_invalid_declaration_never_reaches_the_server(
    server: MockServer, client: EvvaPartnerClient, authorship: str, operator_ref: str | None, match: str
) -> None:
    with pytest.raises(ValueError, match=match):
        client.messages.send_text(
            "cr_1",
            "cv_1",
            "x",
            authorship=authorship,  # type: ignore[arg-type]
            operator_ref=operator_ref,
        )
    assert server.calls("POST", f"{CONV}/messages") == []


def test_the_declarable_vocabulary_is_the_servers() -> None:
    assert c.AUTHORSHIP_VALUES == ("AI_AUTOMATED", "HUMAN_AUTHORED", "AI_DRAFTED_HUMAN_SENT")
    assert c.OPERATOR_AUTHORSHIPS == ("HUMAN_AUTHORED", "AI_DRAFTED_HUMAN_SENT")
    assert c.SCOPE_OPERATOR_AUTHORSHIP in c.APPLICATION_SCOPES
    assert c.DEFAULT_AUTHORSHIP == "AI_AUTOMATED"


def test_bulk_items_declare_their_authorship(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("POST", c.BULK_MESSAGES_PATH, Resp(207, {"items": []}))
    client.bulk.send_messages(
        [
            {"creatorId": "cr_1", "conversationId": "cv_1", "body": "a"},
            {
                "creatorId": "cr_1",
                "conversationId": "cv_2",
                "body": "b",
                "authorship": "HUMAN_AUTHORED",
                "operatorRef": "op-2",
            },
        ]
    )
    items = server.calls("POST", c.BULK_MESSAGES_PATH)[0].json["items"]
    assert items[0]["authorship"] == "AI_AUTOMATED"
    assert "operatorRef" not in items[0]
    assert items[1]["operatorRef"] == "op-2"
    with pytest.raises(ValueError, match="needs operator_ref"):
        client.bulk.send_messages(
            [{"creatorId": "cr_1", "conversationId": "cv_1", "body": "a", "authorship": "HUMAN_AUTHORED"}]
        )


async def test_async_send_declares_the_operator(server: MockServer, aclient: AsyncEvvaPartnerClient) -> None:
    server.on("POST", f"{CONV}/messages", Resp(201, MESSAGE))
    message = await aclient.messages.send_media(
        "cr_1", "cv_1", ["ma_1"], authorship="HUMAN_AUTHORED", operator_ref="crm-op-3"
    )
    assert message["id"] == "m_1"
    assert server.calls("POST", f"{CONV}/messages")[0].json["operatorRef"] == "crm-op-3"


def test_message_status_words_are_the_dtos() -> None:
    """Sent / delivered / read from ``receipt``, purchased from ``paid.purchased`` only."""
    assert message_status_of({"receipt": "delivered", "paid": None}) == "delivered"
    assert message_status_of({"receipt": "read", "paid": {"purchased": True}}) == "purchased"
    assert message_status_of({"receipt": "read", "paid": {"purchased": None}}) == "read"
    assert message_status_of({"receipt": None, "paid": None}) is None  # the fan's own message
    assert message_status_of({"messageId": "m", "receipt": "sent", "paid": None}) == "sent"  # MessageStatus
    assert dict(c.MESSAGE_STATUS_EVENTS) == models._EVENT_STATUS
    assert status_of_event("message.read") == "read"
    assert status_of_event("ppv.purchased") == "purchased"
    assert status_of_event("message.received") is None
    assert set(c.MESSAGE_STATUS_EVENTS) <= set(c.EVENT_TYPES)
    assert c.MESSAGE_STATUSES == ("sent", "delivered", "read", "purchased")


def test_events_carry_the_buyer_pseudonym_and_status() -> None:
    ref = "buyer_" + "A" * 21 + "-"
    event = parse_event(
        {
            "eventId": "evt_1",
            "type": "message.delivered",
            "schemaVersion": 1,
            "creatorId": "cr_1",
            "conversationId": "cv_1",
            "cursor": "c1",
            "data": {"conversationId": "cv_1", "messageIds": ["m_1"], "truncated": False, "buyerRef": ref},
        }
    )
    assert event.buyer_ref == ref
    assert is_buyer_ref(ref)
    assert not is_buyer_ref("user_123")
    assert event.message_status == "delivered"
    access = parse_event({"eventId": "evt_2", "type": "access.revoked", "data": {}})
    assert access.buyer_ref is None
    assert access.message_status is None
