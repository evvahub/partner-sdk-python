"""Response shapes as ``TypedDict``s.

They type what the SDK reads and what an integration most often needs; they do not validate. The API is
additive (only additive changes in ``v1``), so every dict may carry more keys than listed here and the SDK
passes them through untouched. ``total=False`` throughout: a field the caller lacks the scope for is simply
absent.

Field names follow the server's existing DTOs where they exist; shapes for routes the server does not serve
yet are provisional.

Every REST schema is GENERATED from openapi.yaml into :mod:`evva_partner.schemas` (the types of
``client.operations``). The names below that have a served DTO are bound to it — ``Message`` is
``schemas.DirectMessage``, ``MessageStatus`` ``schemas.MessageStatus``, ``Account`` ``schemas.Account``,
``Application`` ``schemas.ApplicationMe``, ``Capabilities`` ``schemas.Capabilities``, ``FetchGrant``
``schemas.MediaFetchGrant`` — so the hand-written helpers and the generated methods speak the same field names
(a message's status has identical names in the REST DTO, ``/events``, realtime, webhooks and
all four SDKs' typed models). The few still hand-written (``Conversation``, ``MediaAsset``, ``Lease``, upload
shapes) are the subset the helpers read across several DTO variants.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Literal, TypeAlias, TypedDict

from . import contract
from . import schemas as _s

JSONObject = dict[str, Any]

#: ``contract.AUTHORSHIP_VALUES`` as a type — what an application may DECLARE: ``AI_AUTOMATED``,
#: or a live CRM operator's ``HUMAN_AUTHORED`` / ``AI_DRAFTED_HUMAN_SENT`` (with ``operator_ref``).
Authorship = Literal["AI_AUTOMATED", "HUMAN_AUTHORED", "AI_DRAFTED_HUMAN_SENT"]

#: A message's REAL status in the REST DTO's own words: ``receipt`` sent | delivered | read, and
#: ``purchased`` = ``paid.purchased`` (the commerce fact).
MessageStatusWord = Literal["sent", "delivered", "read", "purchased"]

#: The served DTOs (generated from openapi.yaml; see the module docstring).
Message: TypeAlias = _s.DirectMessage
MessageStatus: TypeAlias = _s.MessageStatus
Account: TypeAlias = _s.Account
Application: TypeAlias = _s.ApplicationMe
Capabilities: TypeAlias = _s.Capabilities
FetchGrant: TypeAlias = _s.MediaFetchGrant
#: Buyer interest (``read:buyer_interest``): one buyer's summary over the window (``listBuyerInterest`` items
#: and ``getBuyerInterest``'s ``interest``), the detail with a count per UTC day and signal, and what
#: ``openBuyerConversation`` answers.
BuyerInterestSummary: TypeAlias = _s.BuyerInterestSummary
BuyerInterestDetail: TypeAlias = _s.BuyerInterestDetail
BuyerConversationOpened: TypeAlias = _s.BuyerConversationOpened
SandboxSimulation: TypeAlias = _s.SandboxSimulation
#: ``contract.BUYER_INTEREST_SIGNALS`` as a type (openapi ``BuyerInterestSignal``) — open: a word you do not
#: know may still arrive on an event; ignore it.
BuyerInterestSignal: TypeAlias = _s.BuyerInterestSignal
#: ``contract.BUYER_CONTACT_REFUSALS`` as a type (openapi ``BuyerContactRefusal``).
BuyerContactRefusal: TypeAlias = _s.BuyerContactRefusal


def application_id_of(me: Mapping[str, Any]) -> str | None:
    """The application's public id from a ``GET /app/me`` body, or ``None``."""
    record = me.get("application")
    value = record.get("id") if isinstance(record, Mapping) else None
    return value if isinstance(value, str) and value else None


class Conversation(TypedDict, total=False):
    id: str
    lastMessageAt: str | None
    createdAt: str
    unreadCount: int


class MediaAsset(TypedDict, total=False):
    id: str
    kind: str
    mimeType: str
    sizeBytes: int
    status: str
    createdAt: str


class UploadDescriptor(TypedDict, total=False):
    method: str
    url: str
    headers: dict[str, str]
    expiresInSec: int


class UploadSession(TypedDict, total=False):
    id: str
    kind: str
    mimeType: str
    sizeBytes: int
    expiresAt: str


class Lease(TypedDict, total=False):
    """``POST …/lease`` as the server answers it: ``ConversationLease`` (acquire, renew) or ``{conversationId,
    released: true}`` (release). ``fencingToken`` is a decimal string: pass it back verbatim."""

    conversationId: str
    fencingToken: str
    expiresAt: str
    holder: str
    heldByYou: bool
    released: bool


# ── message status and the buyer pseudonym ─────────────────────────────────────────────────────────────────


_RECEIPTS: dict[str, MessageStatusWord] = {"sent": "sent", "delivered": "delivered", "read": "read"}
#: ``contract.MESSAGE_STATUS_EVENTS`` typed (tests pin the two equal).
_EVENT_STATUS: dict[str, MessageStatusWord] = {
    "message.sent": "sent",
    "message.delivered": "delivered",
    "message.read": "read",
    "ppv.purchased": "purchased",
}


def message_status_of(message: Mapping[str, Any]) -> MessageStatusWord | None:
    """The status word of a ``DirectMessage`` or a ``MessageStatus`` answer: ``purchased`` when
    ``paid.purchased`` is true (a sold PPV), else its ``receipt`` (``sent`` / ``delivered`` / ``read``);
    ``None`` on the fan's own messages (no receipt). The words are the DTO's — nothing is inferred from a
    realtime publish."""
    paid = message.get("paid")
    if isinstance(paid, Mapping) and paid.get("purchased") is True:
        return "purchased"
    receipt = message.get("receipt")
    return _RECEIPTS.get(receipt) if isinstance(receipt, str) else None


def status_of_event(event_type: str) -> MessageStatusWord | None:
    """The status an event reports (``message.sent`` / ``message.delivered`` / ``message.read`` /
    ``ppv.purchased``), else ``None``. Its ``data.messageId`` (``messageIds`` for a receipt) names the
    message(s)."""
    return _EVENT_STATUS.get(event_type)


def is_buyer_ref(value: object) -> bool:
    """A well-formed pairwise buyer pseudonym (``buyer_`` + 22 url-safe characters). Opaque: compare, never
    parse."""
    return isinstance(value, str) and contract.BUYER_REF_PATTERN.match(value) is not None


class MessageEventData(TypedDict, total=False):
    """``data`` of ``message.received`` / ``message.sent`` (feed projection ``MESSAGE_CREATED``)."""

    messageId: str
    conversationId: str
    senderRole: str
    authorship: str
    locked: bool
    createdAt: str
    buyerRef: str | None


class MessageReceiptEventData(TypedDict, total=False):
    """``data`` of ``message.delivered`` (``deliveredThrough``, ``acknowledgedAt``) and ``message.read``
    (``readThrough``, ``readAt``): the creator-side messages the fan's ACK / read watermark covered — the
    newest 40 in ``messageIds``, ``truncated`` when there were more."""

    conversationId: str
    messageIds: list[str]
    truncated: bool
    deliveredThrough: str
    acknowledgedAt: str
    readThrough: str
    readAt: str
    buyerRef: str | None


class PpvPurchasedEventData(TypedDict, total=False):
    """``data`` of ``ppv.purchased`` — the commerce fact (needs ``read:revenue`` as well); no amount."""

    messageId: str
    conversationId: str
    purchasedAt: str
    buyerRef: str | None


class BuyerInterestEventData(TypedDict, total=False):
    """``data`` of ``buyer.interest`` (scope ``read:buyer_interest``): a buyer showed interest in the creator.

    ``signal`` is one of ``contract.BUYER_INTEREST_SIGNALS`` (ignore a word you do not know); ``contentId``
    the creator's post a like, save or comment is about, else ``None``; ``buyerRef`` this application's
    pairwise pseudonym of the buyer (the ``{buyerRef}`` of ``getBuyerInterest`` / ``openBuyerConversation``);
    ``sandbox`` is present (``True``) only for a synthetic sandbox creator. The envelope names no
    conversation and its instants are rounded down to the start of the UTC hour.
    """

    signal: str
    contentId: str | None
    buyerRef: str | None
    sandbox: Literal[True]


def buyer_interest_of(event_type: str, data: Mapping[str, Any]) -> BuyerInterestEventData | None:
    """``data`` typed as :class:`BuyerInterestEventData` when ``event_type`` is ``buyer.interest`` and it
    names a signal, else ``None``. Only the four documented fields are kept (well-typed ones only), so a
    later additive field never changes what a caller reads here — ``Event.data`` keeps everything."""
    if event_type != contract.EVENT_BUYER_INTEREST:
        return None
    signal = data.get(contract.EV_SIGNAL)
    if not isinstance(signal, str) or not signal:
        return None
    out: BuyerInterestEventData = {"signal": signal}
    content_id = data.get(contract.EV_CONTENT_ID)
    out["contentId"] = content_id if isinstance(content_id, str) and content_id else None
    buyer_ref = data.get(contract.EV_BUYER_REF)
    out["buyerRef"] = buyer_ref if isinstance(buyer_ref, str) and buyer_ref else None
    if data.get(contract.EV_SANDBOX) is True:
        out["sandbox"] = True
    return out


def contact_refusal_of(summary: Mapping[str, Any]) -> str | None:
    """Why opening a first conversation with this buyer would be refused now (``contact.reason`` of a
    ``BuyerInterestSummary``: one of ``contract.BUYER_CONTACT_REFUSALS``, any other word passed through), or
    ``None`` when ``contact.eligible`` is true."""
    contact = summary.get("contact")
    if not isinstance(contact, Mapping) or contact.get("eligible") is True:
        return None
    reason = contact.get("reason")
    return reason if isinstance(reason, str) and reason else None
