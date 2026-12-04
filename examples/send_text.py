"""Send a text reply, conditionally and idempotently.

    python send_text.py <creatorId> <conversationId> "text" [expectedLastMessageId]

`expected_last_message_id` makes the send conditional: if the buyer wrote again in the meantime the API
answers 409 and nothing is sent, so an automated reply never answers a stale question. The idempotency key
is derived from the inputs so re-running the same command cannot send the reply twice.
"""

from __future__ import annotations

import hashlib
import os
import sys

from evva_partner import ClientSecretBasic, ConflictError, EvvaPartnerClient


def main() -> None:
    creator_id, conversation_id, text = sys.argv[1:4]
    expected = sys.argv[4] if len(sys.argv) > 4 else None
    key = "reply-" + hashlib.sha256(f"{conversation_id}|{expected}|{text}".encode()).hexdigest()[:40]
    auth = ClientSecretBasic(os.environ["EVVA_CLIENT_ID"], os.environ["EVVA_CLIENT_SECRET"])
    with EvvaPartnerClient(base_url=os.environ["EVVA_BASE_URL"], auth=auth) as client:
        try:
            message = client.messages.send_text(
                creator_id, conversation_id, text, expected_last_message_id=expected, idempotency_key=key
            )
        except ConflictError as exc:
            print("not sent, the conversation moved on:", exc.code, exc.request_id)
            return
        print("sent", message.get("id"))


if __name__ == "__main__":
    main()
