from __future__ import annotations

import itertools
import sys
from collections.abc import AsyncIterator, Iterator
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).parent))

from evva_partner import (
    AsyncEvvaPartnerClient,
    ClientSecretBasic,
    EvvaPartnerClient,
    RetryPolicy,
)
from evva_partner.contract import TOKEN_PATH
from mock_http import MockServer, Recorded, Resp
from mock_ws import MockRealtimeServer

# Synthetic test credentials only — nothing here is a real secret.
CLIENT_ID = "app_test_client"
CLIENT_SECRET = "test-secret-value-0001"
#: The application's public id (a CUID, as the channel grammar requires) — distinct from CLIENT_ID.
APP_ID = "cm0appl1cat10n00000000001"


class Sleeps:
    """Records requested sleeps instead of sleeping."""

    def __init__(self) -> None:
        self.calls: list[float] = []

    def __call__(self, seconds: float) -> None:
        self.calls.append(seconds)

    async def async_sleep(self, seconds: float) -> None:
        self.calls.append(seconds)

    def honoured(self, retry_after: list[float], jitter: float = 0.01) -> bool:
        """Each sleep waited its ``Retry-After`` as a FLOOR plus at most one jittered base step."""
        return len(self.calls) == len(retry_after) and all(
            floor <= slept <= floor + jitter for slept, floor in zip(self.calls, retry_after, strict=True)
        )


def token_responder(prefix: str = "evpa_test_tok", expires_in: int = 900) -> Any:
    counter = itertools.count(1)

    def respond(_: Recorded) -> Resp:
        return Resp(
            200,
            {
                "access_token": f"{prefix}{next(counter)}",
                "token_type": "Bearer",
                "expires_in": expires_in,
                "scope": "messages:read messages:write",
            },
        )

    return respond


@pytest.fixture
def server() -> Iterator[MockServer]:
    srv = MockServer().start()
    srv.on("POST", TOKEN_PATH, token_responder())
    yield srv
    srv.stop()


@pytest.fixture
def sleeps() -> Sleeps:
    return Sleeps()


@pytest.fixture
def client(server: MockServer, sleeps: Sleeps) -> Iterator[EvvaPartnerClient]:
    with EvvaPartnerClient(
        base_url=server.url,
        auth=ClientSecretBasic(CLIENT_ID, CLIENT_SECRET),
        retry=RetryPolicy(max_attempts=3, base_delay=0.01, max_delay=0.05),
        sleep=sleeps,
        timeout=5.0,
    ) as c:
        yield c


@pytest.fixture
async def aclient(server: MockServer, sleeps: Sleeps) -> AsyncIterator[AsyncEvvaPartnerClient]:
    async with AsyncEvvaPartnerClient(
        base_url=server.url,
        auth=ClientSecretBasic(CLIENT_ID, CLIENT_SECRET),
        retry=RetryPolicy(max_attempts=3, base_delay=0.01, max_delay=0.05),
        sleep=sleeps.async_sleep,
        timeout=5.0,
    ) as c:
        yield c


@pytest.fixture
async def rt_server() -> AsyncIterator[MockRealtimeServer]:
    srv = await MockRealtimeServer().start()
    yield srv
    await srv.stop()


@pytest.fixture(scope="session")
def rsa_key() -> Any:
    from cryptography.hazmat.primitives.asymmetric import rsa

    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture(scope="session")
def ec_key() -> Any:
    from cryptography.hazmat.primitives.asymmetric import ec

    return ec.generate_private_key(ec.SECP256R1())
