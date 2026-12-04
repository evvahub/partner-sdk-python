"""The read-only smoke script, run against the mock servers exactly as a clean project would run it."""

from __future__ import annotations

import asyncio
import runpy
from pathlib import Path

import pytest

from conftest import CLIENT_ID, CLIENT_SECRET
from evva_partner import contract
from mock_http import MockServer, Resp
from mock_ws import MockRealtimeServer

SMOKE = Path(__file__).resolve().parents[1] / "scripts" / "smoke.py"


async def test_smoke_script_against_the_mocks(
    server: MockServer,
    rt_server: MockRealtimeServer,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    server.on(
        "GET",
        contract.APP_ME_PATH,
        Resp(200, {"application": {"id": "cm0appl1cat10n00000000001"}, "environment": "SANDBOX"}),
    )
    server.on("GET", contract.ACCOUNTS_PATH, Resp(200, {"items": [{"creatorId": "cr_1"}]}))
    server.on("GET", "/partner/v1/accounts/cr_1/conversations", Resp(200, {"items": [], "nextCursor": None}))
    server.on("GET", "/partner/v1/accounts/cr_1/media/assets", Resp(200, {"items": [], "nextCursor": None}))
    server.on("GET", contract.EVENTS_PATH, Resp(200, {"items": [], "nextCursor": None}))
    # /app/capabilities is deliberately not mocked: a 404 is reported as SKIP, not FAIL.
    monkeypatch.setenv("EVVA_BASE_URL", server.url)
    monkeypatch.setenv("EVVA_REALTIME_URL", rt_server.url)
    monkeypatch.setenv("EVVA_CLIENT_ID", CLIENT_ID)
    monkeypatch.setenv("EVVA_CLIENT_SECRET", CLIENT_SECRET)

    main = runpy.run_path(str(SMOKE))["main"]
    failures = await asyncio.to_thread(main)

    out = capsys.readouterr().out
    assert failures == 0, out
    assert out.count("PASS") == 7
    assert "SKIP  GET /app/capabilities" in out
    assert CLIENT_SECRET not in out
    assert "evpa_test_" not in out
    (conn,) = rt_server.connections
    assert conn.subscribed == ["partner:application:cm0appl1cat10n00000000001"]
    assert all(r.method == "GET" or r.path == contract.TOKEN_PATH for r in server.requests)  # read-only


def test_smoke_script_needs_a_base_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EVVA_BASE_URL", raising=False)
    assert runpy.run_path(str(SMOKE))["main"]() == 2
