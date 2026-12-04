from __future__ import annotations

import asyncio
import base64
import json
import logging
import threading
from typing import Any

import httpx
import pytest
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature

from conftest import CLIENT_ID, CLIENT_SECRET, Sleeps, token_responder
from evva_partner import (
    AsyncEvvaPartnerClient,
    AuthError,
    ClientSecretBasic,
    ClientSecretPost,
    ConfigurationError,
    EvvaPartnerClient,
    PrivateKeyJwt,
    RetryPolicy,
    TokenManager,
)
from evva_partner.contract import (
    APP_ME_PATH,
    CLIENT_ASSERTION_TYPE_JWT_BEARER,
    REVOKE_PATH,
    TOKEN_PATH,
)
from mock_http import MockServer, Recorded, Resp

FAST = RetryPolicy(max_attempts=3, base_delay=0.0, max_delay=0.0)


def b64url_decode(segment: str) -> bytes:
    return base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4))


def decode_jwt(token: str) -> tuple[dict[str, Any], dict[str, Any], bytes, bytes]:
    header, claims, signature = token.split(".")
    return (
        json.loads(b64url_decode(header)),
        json.loads(b64url_decode(claims)),
        f"{header}.{claims}".encode(),
        b64url_decode(signature),
    )


def make_client(server: MockServer, auth: Any, sleeps: Sleeps | None = None) -> EvvaPartnerClient:
    return EvvaPartnerClient(
        base_url=server.url, auth=auth, retry=FAST, sleep=sleeps or Sleeps(), timeout=5.0
    )


def test_client_secret_basic_is_the_default_shape(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("GET", APP_ME_PATH, Resp(200, {"application": {"id": "app_1"}}))
    assert dict(client.app.me()) == {"application": {"id": "app_1"}}

    (token_call,) = server.calls("POST", TOKEN_PATH)
    expected = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
    assert token_call.header("authorization") == f"Basic {expected}"
    assert token_call.form == {"grant_type": "client_credentials"}
    assert token_call.header("content-type") == "application/x-www-form-urlencoded"

    (me_call,) = server.calls("GET", APP_ME_PATH)
    assert me_call.header("authorization") == "Bearer evpa_test_tok1"
    assert (me_call.header("user-agent") or "").startswith("evva-partner-sdk-python/")
    assert me_call.header("x-request-id")


def test_basic_credentials_are_form_urlencoded_first(server: MockServer) -> None:
    auth = ClientSecretBasic("app:with space", "s3cret/+=")
    headers: dict[str, str] = {}
    auth.prepare({}, headers, server.url + TOKEN_PATH)
    raw = base64.b64decode(headers["Authorization"].split()[1]).decode()
    assert raw == "app%3Awith+space:s3cret%2F%2B%3D"


def test_client_secret_post_puts_credentials_in_the_form(server: MockServer) -> None:
    server.on("GET", APP_ME_PATH, Resp(200, {}))
    with make_client(server, ClientSecretPost(CLIENT_ID, CLIENT_SECRET)) as c:
        c.app.me()
    (token_call,) = server.calls("POST", TOKEN_PATH)
    assert token_call.header("authorization") is None
    assert token_call.form == {
        "grant_type": "client_credentials",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
    }


def test_scopes_are_requested_space_separated(server: MockServer) -> None:
    server.on("GET", APP_ME_PATH, Resp(200, {}))
    c = EvvaPartnerClient(
        base_url=server.url,
        auth=ClientSecretBasic(CLIENT_ID, CLIENT_SECRET),
        scopes=["messages:read", "messages:write"],
        sleep=Sleeps(),
    )
    with c:
        c.app.me()
    assert server.calls("POST", TOKEN_PATH)[0].form["scope"] == "messages:read messages:write"


@pytest.mark.parametrize("algorithm", ["RS256", "ES256"])
def test_private_key_jwt_assertion_verifies_with_the_public_key(
    server: MockServer, rsa_key: Any, ec_key: Any, algorithm: str
) -> None:
    key = rsa_key if algorithm == "RS256" else ec_key
    pem = key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    )
    server.on("GET", APP_ME_PATH, Resp(200, {}))
    auth = PrivateKeyJwt(CLIENT_ID, pem, key_id="kid-1", algorithm=algorithm, assertion_lifetime_seconds=120)
    with make_client(server, auth) as c:
        c.app.me()

    (token_call,) = server.calls("POST", TOKEN_PATH)
    form = token_call.form
    assert token_call.header("authorization") is None
    assert form["grant_type"] == "client_credentials"
    assert form["client_assertion_type"] == CLIENT_ASSERTION_TYPE_JWT_BEARER
    assert form["client_id"] == CLIENT_ID
    assert "client_secret" not in form
    header, claims, signing_input, signature = decode_jwt(form["client_assertion"])
    assert header == {"alg": algorithm, "kid": "kid-1", "typ": "JWT"}
    assert claims["iss"] == claims["sub"] == CLIENT_ID
    assert claims["aud"] == server.url + TOKEN_PATH
    assert claims["exp"] - claims["iat"] == 120
    assert len(claims["jti"]) >= 16

    public = key.public_key()
    if algorithm == "RS256":
        assert isinstance(public, rsa.RSAPublicKey)
        public.verify(signature, signing_input, padding.PKCS1v15(), hashes.SHA256())
    else:
        assert isinstance(public, ec.EllipticCurvePublicKey)
        assert len(signature) == 64  # raw r || s, as JWS requires — not DER
        der = encode_dss_signature(
            int.from_bytes(signature[:32], "big"), int.from_bytes(signature[32:], "big")
        )
        public.verify(der, signing_input, ec.ECDSA(hashes.SHA256()))


def test_private_key_jwt_mints_a_fresh_jti_for_every_attempt(server: MockServer, rsa_key: Any) -> None:
    responder = token_responder()
    attempts: list[Recorded] = []

    def flaky(req: Recorded) -> Resp:
        attempts.append(req)
        return Resp(503, {"code": "UNAVAILABLE", "error": "busy"}) if len(attempts) < 3 else responder(req)

    server.on("POST", TOKEN_PATH, flaky)
    server.on("GET", APP_ME_PATH, Resp(200, {}))
    with make_client(server, PrivateKeyJwt(CLIENT_ID, rsa_key, key_id="k")) as c:
        c.app.me()
    jtis = [decode_jwt(r.form["client_assertion"])[1]["jti"] for r in attempts]
    assert len(jtis) == 3
    assert len(set(jtis)) == 3


def test_private_key_jwt_configuration_is_checked(rsa_key: Any, ec_key: Any) -> None:
    with pytest.raises(ConfigurationError):
        PrivateKeyJwt(CLIENT_ID, rsa_key, key_id="k", algorithm="ES256")
    with pytest.raises(ConfigurationError):
        PrivateKeyJwt(CLIENT_ID, ec_key, key_id="k", algorithm="RS256")
    with pytest.raises(ConfigurationError):
        PrivateKeyJwt(CLIENT_ID, rsa_key, key_id="k", assertion_lifetime_seconds=301)
    with pytest.raises(ConfigurationError):
        PrivateKeyJwt(CLIENT_ID, rsa_key, key_id="")
    with pytest.raises(ConfigurationError):
        PrivateKeyJwt(CLIENT_ID, b"not a pem", key_id="k")
    small = rsa.generate_private_key(public_exponent=65537, key_size=1024)  # noqa: S505 - must be refused
    with pytest.raises(ConfigurationError):
        PrivateKeyJwt(CLIENT_ID, small, key_id="k")


def test_token_is_cached_across_calls(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("GET", APP_ME_PATH, Resp(200, {}))
    for _ in range(5):
        client.app.me()
    assert len(server.calls("POST", TOKEN_PATH)) == 1
    assert client.tokens.issued_count == 1


def test_token_is_renewed_before_it_expires(server: MockServer) -> None:
    now = [1000.0]
    with httpx.Client() as http:
        manager = TokenManager(
            base_url=server.url,
            auth=ClientSecretBasic(CLIENT_ID, CLIENT_SECRET),
            http=http,
            retry=FAST,
            refresh_margin=60.0,
            clock=lambda: now[0],
            user_agent="t",
        )
        first = manager.get_token()
        now[0] += 839.0  # 61 s before expiry: still fresh
        assert manager.get_token() == first
        now[0] += 2.0  # inside the 60 s margin: renewed proactively
        second = manager.get_token()
        assert second != first
        assert len(server.calls("POST", TOKEN_PATH)) == 2


def test_refresh_margin_is_capped_at_half_a_short_lifetime(server: MockServer) -> None:
    server.on("POST", TOKEN_PATH, token_responder(expires_in=60))
    now = [0.0]
    with httpx.Client() as http:
        manager = TokenManager(
            base_url=server.url,
            auth=ClientSecretBasic(CLIENT_ID, CLIENT_SECRET),
            http=http,
            retry=FAST,
            refresh_margin=60.0,
            clock=lambda: now[0],
            user_agent="t",
        )
        first = manager.get_token()
        now[0] = 29.0
        assert manager.get_token() == first
        now[0] = 31.0
        assert manager.get_token() != first


def test_a_401_re_authenticates_once_and_succeeds(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on(
        "GET",
        APP_ME_PATH,
        Resp(401, {"error": "invalid_token", "error_description": "expired"}),
        Resp(200, {"applicationId": "app_1"}),
    )
    assert dict(client.app.me()) == {"applicationId": "app_1"}
    me_calls = server.calls("GET", APP_ME_PATH)
    assert [c.header("authorization") for c in me_calls] == ["Bearer evpa_test_tok1", "Bearer evpa_test_tok2"]
    assert me_calls[0].header("x-request-id") == me_calls[1].header("x-request-id")
    assert len(server.calls("POST", TOKEN_PATH)) == 2


def test_a_second_401_raises_and_does_not_loop(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("GET", APP_ME_PATH, Resp(401, {"code": "UNAUTHORIZED", "error": "no", "requestId": "rq-1"}))
    with pytest.raises(AuthError) as info:
        client.app.me()
    assert info.value.status == 401
    assert info.value.request_id == "rq-1"
    assert len(server.calls("GET", APP_ME_PATH)) == 2
    assert len(server.calls("POST", TOKEN_PATH)) == 2


def test_a_401_on_a_mutation_is_resent_once_with_the_same_idempotency_key(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    path = "/partner/v1/accounts/cr_1/conversations/cv_1/messages"
    server.on("POST", path, Resp(401, {"error": "invalid_token"}), Resp(201, {"message": {"id": "m1"}}))
    assert dict(client.messages.send_text("cr_1", "cv_1", "hi")) == {"id": "m1"}
    first, second = server.calls("POST", path)
    assert first.header("idempotency-key") == second.header("idempotency-key")


def test_token_refresh_is_single_flight_across_threads(server: MockServer, client: EvvaPartnerClient) -> None:
    responder = token_responder()
    server.on("POST", TOKEN_PATH, lambda req: Resp(**{**responder(req).__dict__, "delay": 0.2}))
    barrier = threading.Barrier(10)
    tokens: list[str] = []

    def worker() -> None:
        barrier.wait()
        tokens.append(client.tokens.get_token())

    threads = [threading.Thread(target=worker) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(server.calls("POST", TOKEN_PATH)) == 1
    assert set(tokens) == {"evpa_test_tok1"}


async def test_token_refresh_is_single_flight_across_tasks(
    server: MockServer, aclient: AsyncEvvaPartnerClient
) -> None:
    responder = token_responder()
    server.on("POST", TOKEN_PATH, lambda req: Resp(**{**responder(req).__dict__, "delay": 0.2}))
    tokens = await asyncio.gather(*(aclient.tokens.get_token() for _ in range(10)))
    assert len(server.calls("POST", TOKEN_PATH)) == 1
    assert set(tokens) == {"evpa_test_tok1"}


async def test_async_401_re_authenticates_once(server: MockServer, aclient: AsyncEvvaPartnerClient) -> None:
    server.on("GET", APP_ME_PATH, Resp(401, {"error": "invalid_token"}), Resp(200, {"ok": True}))
    assert dict(await aclient.app.me()) == {"ok": True}
    assert len(server.calls("POST", TOKEN_PATH)) == 2


def test_token_endpoint_refusal_is_an_auth_error_and_not_retried(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on(
        "POST", TOKEN_PATH, Resp(401, {"error": "invalid_client", "error_description": "unknown client"})
    )
    with pytest.raises(AuthError) as info:
        client.app.me()
    assert info.value.code == "invalid_client"
    assert info.value.message == "unknown client"
    assert len(server.calls("POST", TOKEN_PATH)) == 1
    assert server.calls("GET", APP_ME_PATH) == []


def test_token_endpoint_400_invalid_scope_is_an_auth_error(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    server.on("POST", TOKEN_PATH, Resp(400, {"error": "invalid_scope"}))
    with pytest.raises(AuthError) as info:
        client.tokens.get_token()
    assert info.value.code == "invalid_scope"


def test_token_endpoint_unavailability_is_retried(
    server: MockServer, client: EvvaPartnerClient, sleeps: Sleeps
) -> None:
    ok = {"access_token": "evpa_test_tok1", "token_type": "Bearer", "expires_in": 900}
    server.on(
        "POST",
        TOKEN_PATH,
        Resp(503, {"code": "UNAVAILABLE", "error": "x"}, headers={"Retry-After": "2"}),
        Resp(200, ok),
    )
    assert client.tokens.get_token() == "evpa_test_tok1"
    assert sleeps.honoured([2.0]), sleeps.calls
    first, second = server.calls("POST", TOKEN_PATH)
    assert first.header("x-request-id") == second.header("x-request-id")  # one id per logical call


def test_a_refresh_token_is_never_kept(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on(
        "POST",
        TOKEN_PATH,
        Resp(
            200,
            {
                "access_token": "evpa_test_x",
                "token_type": "Bearer",
                "expires_in": 900,
                "refresh_token": "rt_should_be_ignored",
            },
        ),
    )
    client.tokens.get_token()
    token = client.tokens.current()
    assert token is not None
    assert "rt_should_be_ignored" not in repr(vars(token))


def test_non_bearer_token_type_is_refused(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("POST", TOKEN_PATH, Resp(200, {"access_token": "x", "token_type": "mac", "expires_in": 900}))
    with pytest.raises(AuthError):
        client.tokens.get_token()


def test_revoke_posts_the_token_and_forgets_it(server: MockServer, client: EvvaPartnerClient) -> None:
    server.on("POST", REVOKE_PATH, Resp(200, {}))
    token = client.tokens.get_token()
    client.tokens.revoke()
    (call,) = server.calls("POST", REVOKE_PATH)
    assert call.form == {"token": token, "token_type_hint": "access_token"}
    assert (call.header("authorization") or "").startswith("Basic ")
    assert client.tokens.current() is None


def test_revoke_assertion_is_audienced_to_the_token_endpoint(server: MockServer, ec_key: Any) -> None:
    """`aud` is the TOKEN endpoint URL — for revocation too, as in the TypeScript and Go SDKs."""
    pem = ec_key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    )
    server.on("POST", REVOKE_PATH, Resp(200, {}))
    with make_client(server, PrivateKeyJwt(CLIENT_ID, pem, key_id="kid-1", algorithm="ES256")) as c:
        c.tokens.get_token()
        c.tokens.revoke()
    (call,) = server.calls("POST", REVOKE_PATH)
    _, claims, _, _ = decode_jwt(call.form["client_assertion"])
    assert claims["aud"] == server.url + TOKEN_PATH
    assert "grant_type" not in call.form


def test_secrets_never_appear_in_reprs_or_logs(
    server: MockServer, client: EvvaPartnerClient, rsa_key: Any, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    server.on("GET", APP_ME_PATH, Resp(503, {"code": "UNAVAILABLE", "error": "x"}), Resp(200, {}))
    client.app.me()
    token = client.tokens.get_token()
    texts = [
        repr(ClientSecretBasic(CLIENT_ID, CLIENT_SECRET)),
        repr(ClientSecretPost(CLIENT_ID, CLIENT_SECRET)),
        repr(PrivateKeyJwt(CLIENT_ID, rsa_key, key_id="k")),
        repr(client.tokens.current()),
        repr(client),
        caplog.text,
    ]
    for text in texts:
        assert CLIENT_SECRET not in text
        assert token not in text
        assert "PRIVATE KEY" not in text
    assert "retrying GET" in caplog.text


def test_plain_http_is_refused_for_non_loopback_hosts() -> None:
    with pytest.raises(ConfigurationError):
        EvvaPartnerClient(base_url="http://api.example.com", auth=ClientSecretBasic(CLIENT_ID, CLIENT_SECRET))
    with pytest.raises(ConfigurationError):
        EvvaPartnerClient(
            base_url="https://user:pw@api.example.com", auth=ClientSecretBasic(CLIENT_ID, CLIENT_SECRET)
        )
    ok = EvvaPartnerClient(
        base_url="https://api.example.com/", auth=ClientSecretBasic(CLIENT_ID, CLIENT_SECRET)
    )
    assert ok.base_url == "https://api.example.com"
    ok.close()
