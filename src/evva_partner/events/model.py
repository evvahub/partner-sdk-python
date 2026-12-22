"""The event envelope v1 — one shape for realtime, the durable feed and webhooks."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, cast

from .. import contract
from ..errors import EvvaError
from ..models import BuyerInterestEventData, buyer_interest_of


class EventParseError(EvvaError):
    """An event envelope is missing a required field."""


@dataclass(frozen=True)
class Event:
    """One integration event. ``data`` is minimal and scope-filtered; ``raw`` keeps every field as sent.

    Delivery is at-least-once: deduplicate on :attr:`event_id` — opaque, stable, the same on the feed,
    realtime and webhooks. The event feed delivers in one deterministic order on every read and replay;
    webhooks promise no order. ``occurred_at`` is informational: never order events by it alone.
    """

    event_id: str
    type: str
    schema_version: int
    occurred_at: str | None
    published_at: str | None
    application_id: str | None
    agency_id: str | None
    creator_id: str | None
    conversation_id: str | None
    correlation_id: str | None
    cursor: str | None
    data: dict[str, Any] = field(default_factory=dict)
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    @property
    def is_known_type(self) -> bool:
        return self.type in contract.EVENT_TYPES

    @property
    def buyer_ref(self) -> str | None:
        """``data.buyerRef`` — THIS application's pairwise pseudonym of the buyer: stable across
        tokens, reconnects and replays, identical on REST, the feed, realtime and webhooks;
        ``buyer.interest``, ``subscriber.*`` and ``comment.*`` carry it even without a conversation. ``None``
        when the event names no buyer (access events carry none)."""
        value = self.data.get(contract.EV_BUYER_REF)
        return value if isinstance(value, str) and value else None

    @property
    def buyer_interest(self) -> BuyerInterestEventData | None:
        """``data`` of a ``buyer.interest`` event, typed (``signal``, ``contentId``, ``buyerRef``,
        ``sandbox``), else ``None``. Pass ``buyerRef`` to ``client.buyer_interest.get`` or
        ``open_conversation``."""
        return buyer_interest_of(self.type, self.data)

    @property
    def message_status(self) -> str | None:
        """``sent`` / ``delivered`` / ``read`` / ``purchased`` for a message-status event, else ``None``."""
        return contract.MESSAGE_STATUS_EVENTS.get(self.type)


def _opt_str(body: Mapping[str, Any], key: str) -> str | None:
    value = body.get(key)
    return value if isinstance(value, str) and value else None


def parse_event(body: Any) -> Event:
    """Parse one envelope. Unknown fields are kept in ``raw``; unknown ``type`` values are allowed."""
    if not isinstance(body, Mapping):
        raise EventParseError("event envelope must be a JSON object")
    event_id = body.get(contract.EV_EVENT_ID)
    event_type = body.get(contract.EV_TYPE)
    if not isinstance(event_id, str) or not event_id:
        raise EventParseError("event envelope has no eventId")
    if not isinstance(event_type, str) or not event_type:
        raise EventParseError("event envelope has no type")
    schema_version = body.get(contract.EV_SCHEMA_VERSION, 1)
    data = body.get(contract.EV_DATA)
    return Event(
        event_id=event_id,
        type=event_type,
        schema_version=schema_version if isinstance(schema_version, int) else 1,
        occurred_at=_opt_str(body, contract.EV_OCCURRED_AT),
        published_at=_opt_str(body, contract.EV_PUBLISHED_AT),
        application_id=_opt_str(body, contract.EV_APPLICATION_ID),
        agency_id=_opt_str(body, contract.EV_AGENCY_ID),
        creator_id=_opt_str(body, contract.EV_CREATOR_ID),
        conversation_id=_opt_str(body, contract.EV_CONVERSATION_ID),
        correlation_id=_opt_str(body, contract.EV_CORRELATION_ID),
        cursor=_opt_str(body, contract.EV_CURSOR),
        data=cast("dict[str, Any]", dict(data)) if isinstance(data, Mapping) else {},
        raw=dict(body),
    )
