"""Receive webhooks in FastAPI. FastAPI is not a dependency of the SDK: ``pip install fastapi uvicorn``.

    EVVA_WEBHOOK_SECRET=whsec_... uvicorn webhook_fastapi:app --port 8080

Read the RAW body (``await request.body()``): verifying re-serialised JSON fails. ``AsyncWebhookHandler``
verifies, deduplicates on ``event_id`` and picks the status (see webhook_verify.py).
"""

from __future__ import annotations

import os

from fastapi import FastAPI, Request, Response

from evva_partner import AsyncWebhookHandler, Event

app = FastAPI()
CURRENT, PREVIOUS = os.environ["EVVA_WEBHOOK_SECRET"], os.environ.get("EVVA_WEBHOOK_SECRET_PREVIOUS")


async def on_event(event: Event) -> None:
    # Hand off to a queue/worker; the answer waits for this coroutine.
    print("webhook", event.type, event.event_id, "creator", event.creator_id)


WEBHOOKS = AsyncWebhookHandler([s for s in (CURRENT, PREVIOUS) if s], on_event)


@app.post("/evva/webhooks")
async def evva_webhook(request: Request) -> Response:
    result = await WEBHOOKS.handle(await request.body(), dict(request.headers))
    return Response(status_code=result.status)
