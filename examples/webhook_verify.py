"""Receive webhooks without a framework (stdlib http.server), e.g. behind your own reverse proxy.

    EVVA_WEBHOOK_SECRET=whsec_... python webhook_verify.py   # listens on 127.0.0.1:8080

During a secret rotation set EVVA_WEBHOOK_SECRET_PREVIOUS as well: either secret verifies.
``WebhookHandler`` verifies, deduplicates on ``event_id`` and picks the status: 204 handled or duplicate,
401/400 refused, 500 when ``on_event`` raised (EVVA then retries — at-least-once, up to 12 attempts within
24 h). One endpoint receives every granted creator's events: route on ``event.creator_id``.
"""

from __future__ import annotations

import os
from http.server import BaseHTTPRequestHandler, HTTPServer

from evva_partner import Event, InMemoryDedupStore, WebhookHandler

CURRENT, PREVIOUS = os.environ["EVVA_WEBHOOK_SECRET"], os.environ.get("EVVA_WEBHOOK_SECRET_PREVIOUS")


def on_event(event: Event) -> None:
    # Keep it short (enqueue into your own durable queue): the answer waits for it.
    print("webhook", event.type, event.event_id, "creator", event.creator_id)


# Use the durable store your feed consumer uses (e.g. SQLiteStore): one event, one id on every transport.
WEBHOOKS = WebhookHandler([s for s in (CURRENT, PREVIOUS) if s], on_event, dedup=InMemoryDedupStore())


class Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        result = WEBHOOKS.handle(body, dict(self.headers.items()))
        self.send_response(result.status)
        self.end_headers()


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8080), Handler).serve_forever()
