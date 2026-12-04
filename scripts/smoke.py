"""Read-only smoke test of a real EVVA deployment, for a clean project that has only installed the SDK.

    pip install evva-partner            # or: pip install ./sdks/python
    EVVA_BASE_URL=https://api.<sandbox-domain> EVVA_CLIENT_ID=... EVVA_CLIENT_SECRET=... python smoke.py

Credentials come only from the environment (``EVVA_CLIENT_SECRET``, or ``EVVA_PRIVATE_KEY_PATH`` +
``EVVA_KEY_ID`` [+ ``EVVA_KEY_ALG``] for private_key_jwt). Set ``EVVA_SMOKE_REALTIME=0`` to skip the
WebSocket handshake, ``EVVA_REALTIME_URL`` to override ``wss://<api host>/realtime``. Nothing is written:
no message is sent, no checkpoint is saved server-side.

Each step prints PASS, FAIL or SKIP (SKIP = the endpoint answered 404, i.e. it is PROPOSED and not deployed).
The exit code is the number of failed steps. Point it only at a sandbox you are allowed to use.
"""

from __future__ import annotations

import asyncio
import os
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from evva_partner import (
    ApiError,
    AsyncEvvaPartnerClient,
    ClientAuthentication,
    ClientSecretBasic,
    EvvaError,
    EvvaPartnerClient,
    NotFoundError,
    PrivateKeyJwt,
    RealtimeClient,
    RealtimeError,
    RetryPolicy,
    __version__,
    application_id_of,
    contract,
)

results: list[tuple[str, str, str]] = []


def step(name: str, action: Callable[[], Any]) -> Any:
    started = time.monotonic()
    try:
        value = action()
    except NotFoundError as exc:
        # Note: a 404 counts as SKIP only while the route is not deployed yet; once the sandbox serves the
        #   whole contract, make it FAIL.
        detail = f"404 {exc.code or ''} (PROPOSED, not deployed?) requestId={exc.request_id}"
        results.append((name, "SKIP", detail))
        return None
    except ApiError as exc:
        results.append((name, "FAIL", f"{exc.status} {exc.code or ''} requestId={exc.request_id}"))
        return None
    except EvvaError as exc:
        results.append((name, "FAIL", f"{type(exc).__name__}: {exc.message}"))
        return None
    results.append((name, "PASS", f"{(time.monotonic() - started) * 1000:.0f} ms"))
    return value


def auth_from_env() -> ClientAuthentication:
    client_id = os.environ["EVVA_CLIENT_ID"]
    key_path = os.environ.get("EVVA_PRIVATE_KEY_PATH")
    if key_path:
        return PrivateKeyJwt(
            client_id,
            Path(key_path).read_bytes(),
            key_id=os.environ["EVVA_KEY_ID"],
            algorithm=os.environ.get("EVVA_KEY_ALG", "RS256"),
        )
    return ClientSecretBasic(client_id, os.environ["EVVA_CLIENT_SECRET"])


async def realtime_handshake(base_url: str, auth: ClientAuthentication, application_id: str) -> None:
    realtime_url = os.environ.get("EVVA_REALTIME_URL")  # default: wss://<api host>/realtime
    async with AsyncEvvaPartnerClient(base_url=base_url, auth=auth, realtime_url=realtime_url) as client:
        connected = asyncio.Event()

        def on_state(state: str) -> None:
            if state == "connected":
                connected.set()

        realtime = RealtimeClient(
            tokens=client.tokens,
            url=client.realtime_url,
            channels=[contract.application_channel(application_id)],
            handler=lambda event: None,
            on_state=on_state,
            user_agent=client.user_agent,
            max_reconnect_attempts=1,
            max_auth_failures=0,
        )
        task = asyncio.ensure_future(realtime.run())
        try:
            try:
                await asyncio.wait_for(connected.wait(), timeout=15)
            except TimeoutError:
                raise RealtimeError("no welcome within 15 s") from None
            await asyncio.sleep(1.0)  # let the subscribe answer arrive
        finally:
            realtime.stop()
            await asyncio.wait_for(task, timeout=10)


def main() -> int:
    base_url = os.environ.get("EVVA_BASE_URL")
    if not base_url:
        print("set EVVA_BASE_URL (and credentials) first", file=sys.stderr)
        return 2
    auth = auth_from_env()
    print(f"evva-partner {__version__} smoke against {base_url}")
    with EvvaPartnerClient(base_url=base_url, auth=auth, retry=RetryPolicy(max_attempts=2)) as client:
        if step("oauth token (client_credentials)", client.tokens.get_token) is None:
            return report()
        me = step("GET /app/me", client.app.me) or {}
        step("GET /app/capabilities", client.app.capabilities)
        accounts = step("GET /accounts", client.accounts.list) or []
        if accounts:
            creator_id = accounts[0].get("creatorId", "")
            step("GET /accounts/:id/conversations (1)", lambda: client.conversations.list(creator_id, take=1))
            step("GET /accounts/:id/media/assets (1)", lambda: client.media.list_assets(creator_id, take=1))
        else:
            results.append(("conversations / media", "SKIP", "no assigned creator"))
        step("GET /events (1)", lambda: client.events.list(limit=1))
    application_id = application_id_of(me) if isinstance(me, dict) else None
    if os.environ.get("EVVA_SMOKE_REALTIME", "1") != "0" and application_id:
        step(
            "realtime hello/welcome/subscribe",
            lambda: asyncio.run(realtime_handshake(base_url, auth, application_id)),
        )
    return report()


def report() -> int:
    width = max(len(name) for name, _, _ in results) if results else 0
    for name, outcome, detail in results:
        print(f"{outcome:4}  {name:<{width}}  {detail}")
    return sum(1 for _, outcome, _ in results if outcome == "FAIL")


if __name__ == "__main__":
    sys.exit(main())
