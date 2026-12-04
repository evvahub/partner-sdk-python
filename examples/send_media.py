"""Upload a file into the creator's Vault and send it.

    python send_media.py <creatorId> <conversationId> ./photo.jpg image/jpeg ["caption"]

The bytes go straight to storage (create -> PUT -> finalize); the file is streamed, never loaded whole.
"""

from __future__ import annotations

import os
import sys

from evva_partner import ClientSecretBasic, EvvaPartnerClient


def main() -> None:
    creator_id, conversation_id, path, mime_type = sys.argv[1:5]
    caption = sys.argv[5] if len(sys.argv) > 5 else None
    auth = ClientSecretBasic(os.environ["EVVA_CLIENT_ID"], os.environ["EVVA_CLIENT_SECRET"])
    with EvvaPartnerClient(base_url=os.environ["EVVA_BASE_URL"], auth=auth) as client:
        upload = client.media.upload(creator_id, path, mime_type=mime_type)
        asset_id = upload.asset["id"]
        print("uploaded", asset_id, upload.asset.get("status"))
        message = client.messages.send_media(creator_id, conversation_id, [asset_id], text=caption)
        print("sent", message.get("id"))


if __name__ == "__main__":
    main()
