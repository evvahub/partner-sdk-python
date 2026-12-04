"""The realtime wire protocol — a MIRROR of the server's, not a design.

Envelope: one JSON object per WebSocket TEXT message, eight fields, all present on every frame — ``channel``,
``seq`` and ``correlationId`` are explicit ``null`` when absent::

    {protocolVersion, type, frameId, sentAt, channel, seq, correlationId, payload}

Validation follows the browser realtime client: what this client mints satisfies the server's rules
(``frameId`` charset, canonical ``sentAt`` with exactly three fractional digits and ``Z``, ``seq`` only with a
``channel``), and an unusable inbound frame parses to ``None`` instead of raising. Unknown extra fields are
ignored — that is how the protocol grows without a version bump.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from .. import contract


@dataclass(frozen=True)
class Frame:
    protocol_version: int
    type: str
    frame_id: str
    sent_at: str
    channel: str | None
    seq: int | None
    correlation_id: str | None
    payload: dict[str, Any] = field(default_factory=dict)

    def to_wire(self) -> dict[str, Any]:
        return {
            "protocolVersion": self.protocol_version,
            "type": self.type,
            "frameId": self.frame_id,
            "sentAt": self.sent_at,
            "channel": self.channel,
            "seq": self.seq,
            "correlationId": self.correlation_id,
            "payload": self.payload,
        }


def canonical_instant(now: datetime | None = None) -> str:
    """``YYYY-MM-DDTHH:mm:ss.sssZ`` — what JavaScript's ``toISOString()`` emits and the server requires."""
    moment = (now or datetime.now(UTC)).astimezone(UTC)
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + f"{moment.microsecond // 1000:03d}Z"


def is_delivery_seq(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and contract.SEQ_NONE <= value < 2**53


def build_client_frame(
    frame_type: str,
    frame_id: str,
    payload: dict[str, Any] | None = None,
    *,
    channel: str | None = None,
    seq: int | None = None,
    correlation_id: str | None = None,
    now: datetime | None = None,
) -> Frame:
    if frame_type not in contract.CLIENT_FRAME_TYPES:
        raise ValueError(f"{frame_type!r} is not a client frame type")
    if not contract.FRAME_ID_PATTERN.match(frame_id):
        raise ValueError("frameId must be 1-64 chars of [A-Za-z0-9._-]")
    if seq is not None:
        if channel is None:
            raise ValueError("seq requires a channel")
        if not is_delivery_seq(seq):
            raise ValueError("seq must be a non-negative safe integer")
    sent_at = canonical_instant(now)
    return Frame(
        protocol_version=contract.REALTIME_PROTOCOL_VERSION,
        type=frame_type,
        frame_id=frame_id,
        sent_at=sent_at,
        channel=channel,
        seq=seq,
        correlation_id=correlation_id,
        payload=dict(payload or {}),
    )


def serialize(frame: Frame) -> str:
    text = json.dumps(frame.to_wire(), separators=(",", ":"))
    if len(text.encode("utf-8")) > contract.DEFAULT_MAX_FRAME_BYTES:
        raise ValueError(f"frame exceeds {contract.DEFAULT_MAX_FRAME_BYTES} bytes")
    return text


def parse_server_frame(raw: str | bytes) -> Frame | None:
    """Parse a frame the SERVER sent, or ``None`` if it is unusable (never raises)."""
    if isinstance(raw, bytes):
        # The server speaks TEXT only; a binary message is not a frame.
        return None
    try:
        decoded = json.loads(raw)
    except ValueError:
        return None
    if not isinstance(decoded, dict):
        return None
    version = decoded.get("protocolVersion")
    frame_type = decoded.get("type")
    frame_id = decoded.get("frameId")
    sent_at = decoded.get("sentAt")
    if not isinstance(version, int) or isinstance(version, bool):
        return None
    if frame_type not in contract.SERVER_FRAME_TYPES:
        return None
    if not isinstance(frame_id, str) or not contract.FRAME_ID_PATTERN.match(frame_id):
        return None
    if not isinstance(sent_at, str) or not contract.CANONICAL_INSTANT_PATTERN.match(sent_at):
        return None
    channel = decoded.get("channel")
    if channel is not None and not isinstance(channel, str):
        return None
    seq = decoded.get("seq")
    if seq is not None and (not is_delivery_seq(seq) or channel is None):
        return None
    correlation_id = decoded.get("correlationId")
    if correlation_id is not None and not isinstance(correlation_id, str):
        return None
    payload = decoded.get("payload")
    return Frame(
        protocol_version=version,
        type=str(frame_type),
        frame_id=frame_id,
        sent_at=sent_at,
        channel=channel,
        seq=seq,
        correlation_id=correlation_id,
        payload=payload if isinstance(payload, dict) else {},
    )


def is_retryable_close(code: int | None) -> bool:
    """Everything except 4400 / 4401 / 4406 / 4413 is worth a reconnect (4413 differs from the browser
    client, which retries it; the server marks FRAME_TOO_LARGE non-retryable)."""
    return code is None or code not in contract.NON_RETRYABLE_CLOSE_CODES
