"""Replay the durable feed from a checkpoint (or from an explicit cursor), then keep following it.

    python replay_from_checkpoint.py                 # resume from the stored checkpoint
    python replay_from_checkpoint.py --from <cursor> # replay from a cursor you kept elsewhere

At-least-once: the checkpoint advances only after the handler returned; the dedup set skips events that were
already handled. SIGINT/SIGTERM finishes the in-flight event, saves the checkpoint and exits.
"""

from __future__ import annotations

import os
import sys

from evva_partner import (
    ClientSecretBasic,
    CursorExpiredError,
    Event,
    EvvaPartnerClient,
    FeedConsumer,
    SQLiteStore,
    stop_on_signals,
)


def main() -> None:
    start = sys.argv[sys.argv.index("--from") + 1] if "--from" in sys.argv else None
    store = SQLiteStore(os.environ.get("EVVA_STATE_DB", "evva-state.db"), namespace="replay")
    auth = ClientSecretBasic(os.environ["EVVA_CLIENT_ID"], os.environ["EVVA_CLIENT_SECRET"])
    with EvvaPartnerClient(base_url=os.environ["EVVA_BASE_URL"], auth=auth) as client:
        if start is not None:
            store.save("replay", start)

        def handle(event: Event) -> None:
            print(event.cursor, event.type, event.event_id)

        def on_expired(error: CursorExpiredError, cursor: str | None) -> str | None:
            print(f"cursor {cursor} is older than retention ({error.request_id}); starting from the oldest")
            return None

        consumer = FeedConsumer(
            client,
            consumer_id="replay",
            handler=handle,
            checkpoints=store,
            dedup=store,
            on_cursor_expired=on_expired,
        )
        stop_on_signals(consumer)
        consumer.run()
    store.close()


if __name__ == "__main__":
    main()
