"""The examples run: the persistent webhook dedup store survives a restart of the receiving app.

This starts examples/webhook_persistent_dedup.py as a real process, delivers a signed event, STOPS
the process, starts it again on the same SQLite file and delivers the same event: the second answer is 204
``duplicate`` and the handler did not run again.
"""

from __future__ import annotations

import base64
import json
import os
import signal
import subprocess
import sys
import time
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from evva_partner.webhooks import sign

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "webhook_persistent_dedup.py"
SECRET = "whsec_" + base64.b64encode(b"synthetic-restart-secret-32-byte").decode()


@contextmanager
def receiver(db: Path) -> Iterator[tuple[int, list[str]]]:
    env = {**os.environ, "EVVA_WEBHOOK_SECRET": SECRET, "EVVA_STATE_DB": str(db), "EVVA_WEBHOOK_PORT": "0"}
    proc = subprocess.Popen(  # noqa: S603 - our own example, run with this interpreter
        [sys.executable, str(EXAMPLE)], env=env, stdout=subprocess.PIPE, text=True
    )
    assert proc.stdout is not None
    lines: list[str] = []
    try:
        first = proc.stdout.readline().split()
        assert first[0] == "listening", first
        yield int(first[1]), lines
    finally:
        proc.send_signal(signal.SIGINT)  # a graceful stop: the store is closed
        out, _ = proc.communicate(timeout=10)
        lines.extend(out.splitlines())


def deliver(port: int, event: dict[str, object]) -> int:
    body = json.dumps(event).encode()
    timestamp = int(time.time())
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}/evva/webhooks",
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "webhook-id": str(event["eventId"]),
            "webhook-timestamp": str(timestamp),
            "webhook-signature": sign(SECRET, str(event["eventId"]), timestamp, body),
        },
    )
    with urllib.request.urlopen(request, timeout=10) as response:  # noqa: S310
        return int(response.status)


def test_the_persistent_dedup_store_survives_an_app_restart(tmp_path: Path) -> None:
    db = tmp_path / "evva-state.db"
    event = {
        "eventId": "evt_restart_1",
        "type": "message.received",
        "schemaVersion": 1,
        "creatorId": "cr_1",
        "conversationId": "cv_1",
        "cursor": "c1",
        "data": {"messageId": "m_1", "buyerRef": "buyer_" + "b" * 22},
    }
    with receiver(db) as (port, before):
        assert deliver(port, event) == 204
    assert "handled message.received evt_restart_1" in before
    assert "delivery handled evt_restart_1" in before
    with receiver(db) as (port, after):  # a NEW process on the same file
        assert deliver(port, event) == 204
        assert deliver(port, {**event, "eventId": "evt_restart_2"}) == 204
    assert "delivery duplicate evt_restart_1" in after
    assert "handled message.received evt_restart_1" not in after  # on_event did not run again
    assert "handled message.received evt_restart_2" in after
