"""Typed polling wrappers: ``client.waits`` for the statuses the platform journals no event for.

Each wrapper polls its read until the status is terminal and returns that answer; a FAILED / REFUSED outcome
is an answer, not an exception; the backoff is the shared ``wait_for`` contract (its own tests pin the
delays).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest

from conftest import Sleeps
from evva_partner import AsyncEvvaPartnerClient, EvvaPartnerClient, PollTimeoutError, polling
from mock_http import MockServer, Recorded, Resp

ACC = "/partner/v1/accounts/cr_1"


def sequence(*bodies: dict[str, Any]) -> Callable[[Recorded], Resp]:
    queue = list(bodies)

    def respond(_: Recorded) -> Resp:
        return Resp(200, queue.pop(0) if len(queue) > 1 else queue[0])

    return respond


def test_media_processing_waits_for_every_asked_asset(
    server: MockServer, client: EvvaPartnerClient, sleeps: Sleeps
) -> None:
    seen: list[str | None] = []

    def respond(req: Recorded) -> Resp:
        seen.append(req.query.get("ids"))
        states = ["processing", "processing"] if len(seen) == 1 else ["ready", "processing"]
        if len(seen) >= 3:
            states = ["ready", "failed"]
        return Resp(
            200,
            {
                "assets": [
                    {"mediaAssetId": i, "state": s} for i, s in zip(["ma_1", "ma_2"], states, strict=True)
                ]
            },
        )

    server.on("GET", f"{ACC}/media/assets/status", respond)
    answer = client.waits.media_processing("cr_1", ["ma_1", "ma_2"])
    assert [a["state"] for a in answer["assets"]] == ["ready", "failed"]
    assert seen == ["ma_1,ma_2"] * 3
    assert len(sleeps.calls) == 2
    assert all(delay >= polling.DEFAULT_MIN_DELAY for delay in sleeps.calls)
    with pytest.raises(ValueError, match="media_asset_ids"):
        client.waits.media_processing("cr_1", [])


def test_ai_jobs_and_scheduled_content_wait_for_a_terminal_state(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on(
        "GET",
        f"{ACC}/ai/studio/images/gen_1",
        sequence(
            {"generation": {"ref": "gen_1", "state": "RUNNING"}},
            {"generation": {"ref": "gen_1", "state": "REFUSED"}},
        ),
    )
    assert client.waits.ai_studio_image("cr_1", "gen_1")["generation"]["state"] == "REFUSED"
    server.on(
        "GET",
        f"{ACC}/ai/workflows/runs/run_1",
        sequence(
            {"run": {"ref": "run_1", "state": "PLANNED"}}, {"run": {"ref": "run_1", "state": "SUCCEEDED"}}
        ),
    )
    assert client.waits.ai_workflow_run("cr_1", "run_1")["run"]["state"] == "SUCCEEDED"
    server.on(
        "GET",
        f"{ACC}/ai/automations/runs/run_2",
        sequence(
            {"run": {"runRef": "run_2", "state": "RUNNING"}},
            {"run": {"runRef": "run_2", "state": "CANCELLED"}},
        ),
    )
    assert client.waits.ai_automation_run("cr_1", "run_2")["run"]["state"] == "CANCELLED"
    scheduled = {"status": "DRAFT", "scheduledAt": "2026-12-02T10:00:00.000Z", "publishBlockedReason": None}
    server.on(
        "GET",
        f"{ACC}/content/ct_1",
        sequence(
            {"item": {"id": "ct_1", **scheduled}},
            {"item": {"id": "ct_1", **scheduled, "status": "PUBLISHED"}},
        ),
    )
    assert client.waits.scheduled_content("cr_1", "ct_1")["item"]["status"] == "PUBLISHED"


def test_settled_predicates() -> None:
    assert polling.content_settled({"item": {"status": "DRAFT", "scheduledAt": None}})  # unscheduled
    assert polling.content_settled(
        {"item": {"status": "DRAFT", "scheduledAt": "x", "publishBlockedReason": "R"}}
    )
    assert not polling.content_settled(
        {"item": {"status": "DRAFT", "scheduledAt": "x", "publishBlockedReason": None}}
    )
    assert polling.content_settled({"item": {"status": "ARCHIVED"}})
    assert not polling.media_settled({"assets": [{"mediaAssetId": "a", "state": "ready"}]}, ["a", "b"])
    assert polling.media_settled({"assets": [{"mediaAssetId": "a", "state": "unavailable"}]}, ["a"])
    assert not polling.ai_image_settled({"generation": {"state": "QUEUED"}})
    assert not polling.ai_automation_run_settled({"run": {"state": "REFUSED"}})  # not an automation-run state
    assert polling.ai_workflow_run_settled({"run": {"state": "REFUSED"}})


def test_a_wait_gives_up_at_max_wait_with_the_last_answer(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on(
        "GET", f"{ACC}/ai/studio/images/gen_9", Resp(200, {"generation": {"ref": "gen_9", "state": "QUEUED"}})
    )
    with pytest.raises(PollTimeoutError) as info:
        client.waits.ai_studio_image("cr_1", "gen_9", max_wait=0.0)
    assert info.value.last_value == {"generation": {"ref": "gen_9", "state": "QUEUED"}}


async def test_async_waits(server: MockServer, aclient: AsyncEvvaPartnerClient) -> None:
    server.on(
        "GET",
        f"{ACC}/media/assets/status",
        sequence(
            {"assets": [{"mediaAssetId": "ma_1", "state": "processing"}]},
            {"assets": [{"mediaAssetId": "ma_1", "state": "ready"}]},
        ),
    )
    answer = await aclient.waits.media_processing("cr_1", "ma_1")
    assert answer["assets"][0]["state"] == "ready"
    server.on("GET", f"{ACC}/content/ct_2", Resp(200, {"item": {"id": "ct_2", "status": "PUBLISHED"}}))
    assert (await aclient.waits.scheduled_content("cr_1", "ct_2"))["item"]["status"] == "PUBLISHED"
