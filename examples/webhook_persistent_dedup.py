"""Receive webhooks with a PERSISTENT dedup store that survives an app restart (stdlib http.server + SQLite).

    EVVA_WEBHOOK_SECRET=whsec_... EVVA_STATE_DB=/var/lib/myapp/evva-state.db python
    webhook_persistent_dedup.py

Delivery is at-least-once: EVVA delivers an event again after a timeout, a retry, a manual replay — or because
your app restarted between handling an event and answering it. ``SQLiteStore`` commits the dedup record (WAL,
``synchronous=FULL``) BEFORE the 204 goes out, so after a crash or a deploy the same ``webhook-id`` (= the
event's ``eventId``) is answered 204 ``duplicate`` and ``on_event`` does not run twice. tests/test_examples.py
proves it by restarting this very program between two deliveries of one event.

Use the SAME store for your ``FeedConsumer`` / ``PartnerEventStream`` (one event, one id on every transport).
One SQLite file serves one host; several instances need a shared database — implement ``DedupStore`` (``seen``
/ ``remember``) over it. ``EVVA_WEBHOOK_PORT=0`` picks a free port (printed on start).
"""

from __future__ import annotations

import os
from http.server import BaseHTTPRequestHandler, HTTPServer

from evva_partner import Event, SQLiteStore, WebhookHandler


def main() -> None:
    secrets = [
        s for s in (os.environ["EVVA_WEBHOOK_SECRET"], os.environ.get("EVVA_WEBHOOK_SECRET_PREVIOUS")) if s
    ]
    store = SQLiteStore(os.environ.get("EVVA_STATE_DB", "evva-state.db"))

    def on_event(event: Event) -> None:
        # Keep it short (enqueue into your own durable queue): the answer waits for it; raising answers 500.
        print("handled", event.type, event.event_id, flush=True)

    webhooks = WebhookHandler(secrets, on_event, dedup=store)

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            result = webhooks.handle(body, dict(self.headers.items()))
            print("delivery", result.outcome, result.event_id, flush=True)
            self.send_response(result.status)
            self.end_headers()

        def log_message(self, format: str, *args: object) -> None:
            return

    server = HTTPServer(("127.0.0.1", int(os.environ.get("EVVA_WEBHOOK_PORT", "8080"))), Handler)
    print("listening", server.server_address[1], flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        store.close()


if __name__ == "__main__":
    main()
