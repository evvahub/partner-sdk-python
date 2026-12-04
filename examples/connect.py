"""Minimal connection: authenticate, introspect the application, list the assigned creators.

    EVVA_BASE_URL=https://api.<domain> EVVA_CLIENT_ID=... EVVA_CLIENT_SECRET=... python connect.py

With a registered key instead of a secret (private_key_jwt):

    EVVA_PRIVATE_KEY_PATH=/run/secrets/evva.pem EVVA_KEY_ID=key-2026-12 EVVA_KEY_ALG=ES256 python connect.py
"""

from __future__ import annotations

import os
from pathlib import Path

from evva_partner import (
    ClientAuthentication,
    ClientSecretBasic,
    EvvaPartnerClient,
    PrivateKeyJwt,
    application_id_of,
)


def auth_from_env() -> ClientAuthentication:
    client_id = os.environ["EVVA_CLIENT_ID"]
    key_path = os.environ.get("EVVA_PRIVATE_KEY_PATH")
    if key_path:
        return PrivateKeyJwt(
            client_id,
            Path(key_path).read_bytes(),
            key_id=os.environ["EVVA_KEY_ID"],
            algorithm=os.environ.get("EVVA_KEY_ALG", "RS256"),
        )
    return ClientSecretBasic(client_id, os.environ["EVVA_CLIENT_SECRET"])


def main() -> None:
    with EvvaPartnerClient(base_url=os.environ["EVVA_BASE_URL"], auth=auth_from_env()) as client:
        me = client.app.me()
        print("application:", application_id_of(me), "environment:", me.get("environment"))
        print("scopes:", " ".join(me.get("scopes", [])))
        for account in client.accounts.list():
            print("assigned creator:", account.get("creatorId"))


if __name__ == "__main__":
    main()
