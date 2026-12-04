from __future__ import annotations

import json
from datetime import UTC, datetime

import pytest

from evva_partner import contract
from evva_partner.realtime.protocol import (
    build_client_frame,
    canonical_instant,
    is_retryable_close,
    parse_server_frame,
    serialize,
)


def server_frame(**overrides: object) -> str:
    frame: dict[str, object] = {
        "protocolVersion": 1,
        "type": "event",
        "frameId": "s-1",
        "sentAt": "2026-12-01T10:00:00.000Z",
        "channel": "partner:application:cm0appl1cat10n00000000001",
        "seq": 4,
        "correlationId": None,
        "payload": {"eventId": "e"},
    }
    frame.update(overrides)
    return json.dumps(frame)


def test_client_frames_carry_all_eight_fields_with_explicit_nulls() -> None:
    frame = build_client_frame("ping", "c-1", now=datetime(2026, 12, 1, 10, 0, 0, 5000, tzinfo=UTC))
    wire = json.loads(serialize(frame))
    assert wire == {
        "protocolVersion": 1,
        "type": "ping",
        "frameId": "c-1",
        "sentAt": "2026-12-01T10:00:00.005Z",
        "channel": None,
        "seq": None,
        "correlationId": None,
        "payload": {},
    }


def test_canonical_instant_matches_the_server_pattern() -> None:
    assert contract.CANONICAL_INSTANT_PATTERN.match(canonical_instant())
    assert canonical_instant(datetime(2026, 1, 2, 3, 4, 5, 999999, tzinfo=UTC)) == "2026-01-02T03:04:05.999Z"


def test_client_frame_rules_mirror_the_server() -> None:
    with pytest.raises(ValueError, match="seq requires a channel"):
        build_client_frame("ack", "c-1", seq=3)
    with pytest.raises(ValueError, match="frameId"):
        build_client_frame("ping", "bad id")
    with pytest.raises(ValueError, match="frameId"):
        build_client_frame("ping", "x" * 65)
    with pytest.raises(ValueError, match="not a client frame"):
        build_client_frame("welcome", "c-1")
    with pytest.raises(ValueError, match="non-negative"):
        build_client_frame("ack", "c-1", channel="a:b:c", seq=-1)
    ack = build_client_frame("ack", "c-2", channel="partner:application:cm0appl1cat10n00000000001", seq=7)
    assert (ack.channel, ack.seq) == ("partner:application:cm0appl1cat10n00000000001", 7)


def test_oversized_frames_are_not_minted() -> None:
    frame = build_client_frame("subscribe", "c-1", {"channels": ["x" * contract.DEFAULT_MAX_FRAME_BYTES]})
    with pytest.raises(ValueError, match="exceeds"):
        serialize(frame)


def test_parse_server_frame_accepts_valid_and_ignores_unknown_fields() -> None:
    frame = parse_server_frame(server_frame(extra={"x": 1}))
    assert frame is not None
    assert (frame.type, frame.channel, frame.seq, frame.payload) == (
        "event",
        "partner:application:cm0appl1cat10n00000000001",
        4,
        {"eventId": "e"},
    )


@pytest.mark.parametrize(
    "raw",
    [
        "not json",
        "[]",
        server_frame(type="hello"),  # a client type arriving inbound
        server_frame(type="mystery"),
        server_frame(frameId="bad id"),
        server_frame(sentAt="2026-12-01T10:00:00Z"),  # no milliseconds
        server_frame(seq=-1),
        server_frame(seq=True),
        server_frame(channel=None),  # seq without a channel
        server_frame(protocolVersion="1"),
        server_frame(channel=5),
    ],
)
def test_parse_server_frame_returns_none_for_unusable_frames(raw: str) -> None:
    assert parse_server_frame(raw) is None


def test_binary_messages_are_not_frames() -> None:
    assert parse_server_frame(server_frame().encode()) is None


def test_non_object_payload_becomes_empty() -> None:
    frame = parse_server_frame(server_frame(type="pong", channel=None, seq=None, payload=[1, 2]))
    assert frame is not None
    assert frame.payload == {}


def test_close_code_retry_reading_matches_the_browser_client() -> None:
    for code in (4400, 4401, 4406, 4413):
        assert not is_retryable_close(code)
    assert not is_retryable_close(4413)  # the server's contract (closeReason.ts) and the TS SDK agree
    for retryable in (1000, 1001, 1006, 4408, 4429, 4440, 4500, None):
        assert is_retryable_close(retryable)


def test_application_channel() -> None:
    assert (
        contract.application_channel("cm0appl1cat10n00000000001")
        == "partner:application:cm0appl1cat10n00000000001"
    )
    uuid = "0b9a3c1e-7d2f-4a6b-9c8d-1e2f3a4b5c6d"
    assert contract.application_channel(uuid) == f"partner:application:{uuid}"
    # The OAuth client_id is NOT the application id; neither are typed or malformed ids.
    for bad in ("app_1", "app_test_client", "a:b", "", "C" + "m0appl1cat10n00000000001", "c" + "x" * 23):
        with pytest.raises(ValueError, match="CUID or UUID"):
            contract.application_channel(bad)
