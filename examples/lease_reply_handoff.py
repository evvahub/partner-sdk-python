"""Coordinate with people: hold the conversation's lease, reply under it, or hand off to a person.

    python lease_reply_handoff.py <creatorId> <conversationId> "reply text" [--handoff]

The lease lasts 60 s by default (15-300 s) and renews itself at a third of its life while the ``with`` block
runs; it is released on exit. Every write under the lease (send, paid send, AI fan-reply send, bulk items,
edit, retract, reaction, pin, unpin) carries its current fencing token — mandatory, attached by the client;
nothing is ever sent without it: if a person (or another instance) takes the conversation over, the next
send is refused (``LeaseHeldError`` / ``StaleFencingTokenError``, or ``LeaseLostError`` locally once the loss
is known) instead of talking over them. A staff reply pauses automation (``AutomationPausedError``, 5 min by
default) — never retry into it.
"""

from __future__ import annotations

import os
import sys

from evva_partner import (
    AutomationPausedError,
    ClientSecretBasic,
    ConflictError,
    EvvaPartnerClient,
    LeaseHeldError,
    LeaseLostError,
)


def main() -> None:
    creator_id, conversation_id, text = sys.argv[1:4]
    handoff = "--handoff" in sys.argv[4:]
    auth = ClientSecretBasic(os.environ["EVVA_CLIENT_ID"], os.environ["EVVA_CLIENT_SECRET"])
    with EvvaPartnerClient(base_url=os.environ["EVVA_BASE_URL"], auth=auth) as client:
        try:
            with client.leases.hold(creator_id, conversation_id) as held:
                if handoff:
                    client.leases.handoff(
                        creator_id,
                        conversation_id,
                        reason="buyer_requested_human",
                        fencing_token=held.fencing_token,
                    )
                    print("handed off to a person")
                    return
                # The lease's CURRENT fencing token is mandatory on every write under it; the client attaches
                # it for you (and refuses to send once the lease is lost — LeaseLostError).
                client.messages.send_text(creator_id, conversation_id, text)
                print("replied under lease", held.fencing_token)
        except AutomationPausedError as exc:
            print("a person replied; automation resumes in", exc.retry_after, "s")
        except LeaseHeldError as exc:
            print("someone else is answering; free in", exc.retry_after, "s")
        except ConflictError as exc:
            print("lease lost; not replying:", exc.code)
        except LeaseLostError as exc:
            print("lease lost; not replying:", exc.reason)


if __name__ == "__main__":
    main()
