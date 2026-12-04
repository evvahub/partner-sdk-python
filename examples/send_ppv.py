"""Send a pay-per-view message.

    python send_ppv.py <creatorId> <conversationId> <mediaAssetId> <priceCents> ["teaser text"]

The price is whole minor units (500 = $5.00). Nothing is charged here: money moves only when the buyer
unlocks the message, through the platform's existing checkout.
"""

from __future__ import annotations

import os
import sys

from evva_partner import ClientSecretBasic, EvvaPartnerClient


def main() -> None:
    creator_id, conversation_id, asset_id, price = sys.argv[1:5]
    teaser = sys.argv[5] if len(sys.argv) > 5 else None
    auth = ClientSecretBasic(os.environ["EVVA_CLIENT_ID"], os.environ["EVVA_CLIENT_SECRET"])
    with EvvaPartnerClient(base_url=os.environ["EVVA_BASE_URL"], auth=auth) as client:
        message = client.paid_messages.send(
            creator_id,
            conversation_id,
            price_minor=int(price),
            media=[asset_id],
            text=teaser,
            blur_preview=True,
        )
        print("sent PPV", message.get("id"), message.get("paid"))


if __name__ == "__main__":
    main()
