"""The shared webhook test vectors (``tests/fixtures/webhook-vectors.json``), the same for every official SDK.

One fixture for all of them, so no verdict, signature or answered status can differ between SDKs.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from evva_partner import (
    WEBHOOK_RESPONSE_STATUS,
    WebhookHandler,
    WebhookVerificationError,
    contract,
    verify_signature,
    verify_webhook,
)
from evva_partner.webhooks import sign

FIXTURE_PATH = Path(__file__).resolve().parent / "fixtures" / "webhook-vectors.json"
FIXTURE: dict[str, Any] = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def test_the_fixture_is_this_scheme_and_covers_every_reason() -> None:
    assert FIXTURE["scheme"] == "standard-webhooks-v1" == contract.WEBHOOK_SCHEME
    assert FIXTURE["toleranceSeconds"] == contract.WEBHOOK_TOLERANCE_SECONDS
    verdicts = {vector["expect"] for vector in FIXTURE["verification"] + FIXTURE["payload"]}
    assert set(FIXTURE["reasons"]) <= verdicts


@pytest.mark.parametrize("vector", FIXTURE["signing"], ids=lambda v: v["name"])
def test_shared_signing_vector(vector: dict[str, Any]) -> None:
    assert sign(vector["secret"], vector["id"], vector["timestamp"], vector["body"]) == vector["signature"]


def _verdict(run: Any) -> str:
    try:
        run()
    except WebhookVerificationError as exc:
        return exc.reason
    return "ok"


@pytest.mark.parametrize("vector", FIXTURE["verification"], ids=lambda v: v["name"])
def test_shared_verification_vector(vector: dict[str, Any]) -> None:
    def run() -> str:
        return verify_signature(
            vector["body"],
            vector["headers"],
            vector["secrets"],
            tolerance_seconds=FIXTURE["toleranceSeconds"],
            now=vector["now"],
        )

    assert _verdict(run) == vector["expect"]
    if vector["expect"] == "ok":
        assert run() == vector["id"]


@pytest.mark.parametrize("vector", FIXTURE["payload"], ids=lambda v: v["name"])
def test_shared_payload_vector(vector: dict[str, Any]) -> None:
    def run() -> Any:
        return verify_webhook(vector["body"], vector["headers"], vector["secrets"], now=vector["now"])

    assert _verdict(run) == vector["expect"]
    if vector["expect"] == "ok":
        event = run()
        assert (event.event_id, event.type) == (vector["eventId"], vector["type"])


def test_the_handler_answers_exactly_the_statuses_of_the_shared_fixture() -> None:
    assert dict(WEBHOOK_RESPONSE_STATUS) == FIXTURE["responses"]


@pytest.mark.parametrize(
    "vector",
    [v for v in FIXTURE["verification"] if v["expect"] != "ok"] + FIXTURE["payload"],
    ids=lambda v: v["name"],
)
def test_the_handler_answers_the_fixture_status(vector: dict[str, Any]) -> None:
    handled: list[str] = []
    handler = WebhookHandler(
        vector["secrets"], lambda event: handled.append(event.event_id), clock=lambda: vector["now"]
    )
    result = handler.handle(vector["body"], vector["headers"])
    outcome = "handled" if vector["expect"] == "ok" else vector["expect"]
    assert (result.outcome, result.status) == (outcome, FIXTURE["responses"][outcome])
    assert handled == ([vector["eventId"]] if vector["expect"] == "ok" else [])
    assert result.event_id == (vector["eventId"] if vector["expect"] == "ok" else None)
