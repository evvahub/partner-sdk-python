"""Receive messages: realtime for latency, the durable feed as the record (and the fallback).

Events are deduplicated and checkpointed in a local SQLite file, so a restart resumes where it stopped and a
reconnect that lost realtime frames catches up from the feed. Ctrl-C / SIGTERM stops gracefully.

    EVVA_BASE_URL=... EVVA_CLIENT_ID=... EVVA_CLIENT_SECRET=... python receive_messages.py
"""

from __future__ import annotations

import asyncio
import os
import signal

from evva_partner import (
    AsyncEvvaPartnerClient,
    ClientSecretBasic,
    CursorExpiredError,
    Event,
    PartnerEventStream,
    SQLiteStore,
)


async def main() -> None:
    store = SQLiteStore(os.environ.get("EVVA_STATE_DB", "evva-state.db"), namespace="receive-messages")
    auth = ClientSecretBasic(os.environ["EVVA_CLIENT_ID"], os.environ["EVVA_CLIENT_SECRET"])
    async with AsyncEvvaPartnerClient(base_url=os.environ["EVVA_BASE_URL"], auth=auth) as client:

        async def on_event(event: Event) -> None:
            if event.type == "message.received":
                print(f"[{event.creator_id}] conversation {event.conversation_id}: {event.data}")
            else:
                print("event", event.type, event.event_id)

        def on_cursor_expired(error: CursorExpiredError, cursor: str | None) -> str | None:
            # Offline for longer than the feed's retention: re-read what you depend on over REST here,
            # then continue from the oldest retained event.
            print("feed cursor expired; resynchronising from REST")
            return None

        stream = PartnerEventStream(
            client,
            consumer_id="receive-messages",
            handler=on_event,
            checkpoints=store,
            dedup=store,
            on_cursor_expired=on_cursor_expired,
        )
        loop = asyncio.get_running_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, stream.stop)
        await stream.run()
    store.close()


if __name__ == "__main__":
    asyncio.run(main())
