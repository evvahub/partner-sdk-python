"""OAuth 2.0 ``client_credentials`` for an EVVA partner application.

Three client authentication methods:

* :class:`ClientSecretBasic` (default) — ``Authorization: Basic base64(client_id:client_secret)``, each part
  form-urlencoded first as RFC 6749 section 2.3.1 requires;
* :class:`ClientSecretPost` — ``client_id`` and ``client_secret`` in the form body;
* :class:`PrivateKeyJwt` — RFC 7523 client assertion signed with RS256 or ES256: ``iss = sub = client_id``,
  ``aud`` = the token endpoint URL, ``iat``, ``exp`` at most 5 minutes later, random single-use ``jti`` and a
  ``kid`` header naming the registered public key. A fresh assertion is minted for every token request,
  including every retry, because the server refuses a ``jti`` it has seen.

:class:`TokenManager` / :class:`AsyncTokenManager` cache the access token, renew it *before* it expires
(``refresh_margin``), make sure only one renewal runs at a time however many callers need a token (single
flight), and let the HTTP layer drop a token the server refused (one re-authentication per call). There is
no refresh token in this grant, and the token itself is opaque: ``evpa_live_``/``evpa_test_`` is never
parsed.

Retrying the token request: a ``client_credentials`` grant has no side effect that a repeat duplicates (no
refresh-token rotation, no consent), so the token request is retried on network errors, 429 and 5xx like a
safe request. 400/401 from the token endpoint are never retried.
"""

from __future__ import annotations

import asyncio
import base64
import threading
import time
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable
from urllib.parse import quote_plus

import httpx

from . import _jwt, contract
from ._http import async_send_with_retry, decode_json, new_request_id, send_with_retry
from .errors import AuthError, ConfigurationError
from .redaction import REDACTED, Secret
from .retry import RetryPolicy

#: Renew this long before ``expires_in`` runs out (capped at half the token's lifetime).
DEFAULT_REFRESH_MARGIN_SECONDS = 60.0
#: Used only if a token response omits ``expires_in`` (RFC 6749 makes it RECOMMENDED, not REQUIRED).
#: Decision (aligned with the TypeScript SDK): the planned TTL, 900 s; proactive renewal and the one
#: re-authentication on 401 cover a server whose real TTL is shorter.
FALLBACK_EXPIRES_IN_SECONDS = float(contract.DEFAULT_EXPIRES_IN_SECONDS)


@runtime_checkable
class ClientAuthentication(Protocol):
    """How the client proves its identity to the token endpoint."""

    @property
    def client_id(self) -> str: ...

    def prepare(self, form: dict[str, str], headers: dict[str, str], token_url: str) -> None:
        """Add this method's credentials to one token request (called once per attempt)."""
        ...


def _secret(value: str | Secret) -> Secret:
    return value if isinstance(value, Secret) else Secret(value)


def _check_client_id(client_id: str) -> str:
    if not isinstance(client_id, str) or not client_id.strip():
        raise ConfigurationError("client_id must be a non-empty string")
    return client_id


class ClientSecretBasic:
    """HTTP Basic client authentication (the default)."""

    def __init__(self, client_id: str, client_secret: str | Secret) -> None:
        self._client_id = _check_client_id(client_id)
        self._secret = _secret(client_secret)

    @property
    def client_id(self) -> str:
        return self._client_id

    def prepare(self, form: dict[str, str], headers: dict[str, str], token_url: str) -> None:
        raw = f"{quote_plus(self._client_id)}:{quote_plus(self._secret.reveal())}"
        headers[contract.H_AUTHORIZATION] = "Basic " + base64.b64encode(raw.encode("utf-8")).decode("ascii")

    def __repr__(self) -> str:
        return f"ClientSecretBasic(client_id={self._client_id!r}, client_secret={REDACTED})"


class ClientSecretPost:
    """``client_secret_post``: credentials in the form body."""

    def __init__(self, client_id: str, client_secret: str | Secret) -> None:
        self._client_id = _check_client_id(client_id)
        self._secret = _secret(client_secret)

    @property
    def client_id(self) -> str:
        return self._client_id

    def prepare(self, form: dict[str, str], headers: dict[str, str], token_url: str) -> None:
        form["client_id"] = self._client_id
        form["client_secret"] = self._secret.reveal()

    def __repr__(self) -> str:
        return f"ClientSecretPost(client_id={self._client_id!r}, client_secret={REDACTED})"


class PrivateKeyJwt:
    """``private_key_jwt`` (RFC 7523) with RS256 or ES256.

    ``private_key`` is a PEM string/bytes or a loaded ``cryptography`` key. ``key_id`` is the ``kid`` of the
    public key registered for the application. ``clock`` returns Unix seconds; if the host clock is known to
    drift, keep it NTP-synchronised — the server accepts assertions only inside a short window.
    """

    def __init__(
        self,
        client_id: str,
        private_key: Any,
        *,
        key_id: str,
        algorithm: str = "RS256",
        assertion_lifetime_seconds: int = 60,
        password: bytes | None = None,
        clock: Callable[[], float] = time.time,
    ) -> None:
        self._client_id = _check_client_id(client_id)
        if algorithm not in _jwt.SUPPORTED_ALGORITHMS:
            raise ConfigurationError(f"algorithm must be one of {_jwt.SUPPORTED_ALGORITHMS}")
        if not key_id:
            raise ConfigurationError("key_id (the registered public key's kid) is required")
        if not 1 <= assertion_lifetime_seconds <= contract.MAX_CLIENT_ASSERTION_LIFETIME_SECONDS:
            raise ConfigurationError(
                f"assertion_lifetime_seconds must be 1..{contract.MAX_CLIENT_ASSERTION_LIFETIME_SECONDS}"
            )
        key = _jwt.load_private_key(private_key, password)
        _jwt.check_key_matches(key, algorithm)
        self._key = key
        self._key_id = key_id
        self._algorithm = algorithm
        self._lifetime = assertion_lifetime_seconds
        self._clock = clock

    @property
    def client_id(self) -> str:
        return self._client_id

    def assertion(self, token_url: str) -> str:
        """Mint one single-use client assertion for ``token_url``."""
        return _jwt.build_client_assertion(
            key=self._key,
            algorithm=self._algorithm,
            key_id=self._key_id,
            client_id=self._client_id,
            audience=token_url,
            issued_at=int(self._clock()),
            lifetime_seconds=self._lifetime,
        )

    def prepare(self, form: dict[str, str], headers: dict[str, str], token_url: str) -> None:
        form["client_id"] = self._client_id
        form["client_assertion_type"] = contract.CLIENT_ASSERTION_TYPE_JWT_BEARER
        form["client_assertion"] = self.assertion(token_url)

    def __repr__(self) -> str:
        return (
            f"PrivateKeyJwt(client_id={self._client_id!r}, key_id={self._key_id!r}, "
            f"algorithm={self._algorithm!r}, private_key={REDACTED})"
        )


@dataclass(frozen=True, repr=False)
class AccessToken:
    """A cached access token. ``expires_at`` is on the manager's monotonic clock."""

    value: str
    token_type: str
    expires_in: float
    obtained_at: float
    scopes: tuple[str, ...] = field(default_factory=tuple)

    @property
    def expires_at(self) -> float:
        return self.obtained_at + self.expires_in

    def __repr__(self) -> str:
        return (
            f"AccessToken(value={REDACTED}, token_type={self.token_type!r}, "
            f"expires_in={self.expires_in}, scopes={self.scopes!r})"
        )


def parse_token_response(body: Any, *, obtained_at: float, request_id: str | None) -> AccessToken:
    if not isinstance(body, dict):
        raise AuthError("token endpoint returned no JSON object", status=200, request_id=request_id)
    value = body.get("access_token")
    token_type = body.get("token_type", "Bearer")
    if not isinstance(value, str) or not value:
        raise AuthError("token endpoint returned no access_token", status=200, request_id=request_id)
    if not isinstance(token_type, str) or token_type.lower() != "bearer":
        raise AuthError("token endpoint returned a non-Bearer token", status=200, request_id=request_id)
    raw_expires = body.get("expires_in")
    expires_in = FALLBACK_EXPIRES_IN_SECONDS
    if isinstance(raw_expires, (int, float)) and not isinstance(raw_expires, bool) and raw_expires > 0:
        expires_in = float(raw_expires)
    scope = body.get("scope")
    scopes = tuple(scope.split()) if isinstance(scope, str) else ()
    # A refresh_token, if a server ever sent one, is deliberately ignored: this grant re-authenticates.
    return AccessToken(
        value=value,
        token_type="Bearer",  # noqa: S106 - the OAuth token type name, not a credential
        expires_in=expires_in,
        obtained_at=obtained_at,
        scopes=scopes,
    )


class _TokenBase:
    def __init__(
        self,
        *,
        base_url: str,
        auth: ClientAuthentication,
        scopes: Sequence[str] | None,
        retry: RetryPolicy,
        refresh_margin: float,
        clock: Callable[[], float],
        user_agent: str,
    ) -> None:
        if not isinstance(auth, ClientAuthentication):
            raise ConfigurationError("auth must be ClientSecretBasic, ClientSecretPost or PrivateKeyJwt")
        if refresh_margin < 0:
            raise ConfigurationError("refresh_margin must be >= 0")
        self.token_url = base_url.rstrip("/") + contract.OPERATIONS["issueToken"].path
        self.revoke_url = base_url.rstrip("/") + contract.OPERATIONS["revokeToken"].path
        self._auth = auth
        self._scopes = tuple(scopes) if scopes else ()
        self._retry = retry
        self._margin = refresh_margin
        self._clock = clock
        self._user_agent = user_agent
        self._token: AccessToken | None = None
        #: Number of token requests that reached the endpoint and succeeded (observability and tests).
        self.issued_count = 0

    @property
    def client_id(self) -> str:
        return self._auth.client_id

    def current(self) -> AccessToken | None:
        return self._token

    def expires_in(self) -> float | None:
        """Seconds until the cached token expires (``None`` without one). Used to schedule reconnects."""
        token = self._token
        return None if token is None else token.expires_at - self._clock()

    def _fresh(self, token: AccessToken) -> bool:
        margin = min(self._margin, token.expires_in / 2)
        return self._clock() < token.expires_at - margin

    def _drop(self, value: str | None) -> None:
        if value is None or (self._token is not None and self._token.value == value):
            self._token = None

    def _token_request_parts(self, request_id: str) -> tuple[dict[str, str], dict[str, str]]:
        form = {"grant_type": contract.GRANT_TYPE_CLIENT_CREDENTIALS}
        if self._scopes:
            form["scope"] = " ".join(self._scopes)
        headers = {
            contract.H_USER_AGENT: self._user_agent,
            "Accept": "application/json",
            contract.H_REQUEST_ID: request_id,
        }
        self._auth.prepare(form, headers, self.token_url)
        return form, headers

    def _revoke_parts(self, token: str, request_id: str) -> tuple[dict[str, str], dict[str, str]]:
        form = {"token": token, "token_type_hint": "access_token"}
        headers = {
            contract.H_USER_AGENT: self._user_agent,
            "Accept": "application/json",
            contract.H_REQUEST_ID: request_id,
        }
        # The client authenticates exactly as on the token endpoint, and a private_key_jwt assertion's `aud`
        # is the TOKEN endpoint URL here too (the TypeScript and Go SDKs do the same). It used to be the
        # revocation URL.
        self._auth.prepare(form, headers, self.token_url)
        form.pop("grant_type", None)
        return form, headers

    def _accept(self, response: httpx.Response, started: float) -> AccessToken:
        token = parse_token_response(
            decode_json(response), obtained_at=started, request_id=response.headers.get(contract.H_REQUEST_ID)
        )
        self._token = token
        self.issued_count += 1
        return token


class TokenManager(_TokenBase):
    """Thread-safe token cache with proactive, single-flight renewal (sync)."""

    def __init__(
        self,
        *,
        base_url: str,
        auth: ClientAuthentication,
        http: httpx.Client,
        scopes: Sequence[str] | None = None,
        retry: RetryPolicy | None = None,
        refresh_margin: float = DEFAULT_REFRESH_MARGIN_SECONDS,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
        user_agent: str,
    ) -> None:
        super().__init__(
            base_url=base_url,
            auth=auth,
            scopes=scopes,
            retry=retry or RetryPolicy(),
            refresh_margin=refresh_margin,
            clock=clock,
            user_agent=user_agent,
        )
        self._http = http
        self._sleep = sleep
        self._lock = threading.Lock()

    def get_token(self) -> str:
        """A valid access token, renewing it first if it is missing or about to expire."""
        token = self._token
        if token is not None and self._fresh(token):
            return token.value
        with self._lock:
            token = self._token
            if token is not None and self._fresh(token):
                return token.value
            return self._fetch().value

    def invalidate(self, token: str | None = None) -> None:
        """Drop the cached token (only if it is still ``token``, so a concurrent renewal is not undone)."""
        with self._lock:
            self._drop(token)

    def _fetch(self) -> AccessToken:
        started = self._clock()
        request_id = new_request_id()  # one per token request, reused by its retries

        def build() -> httpx.Request:
            form, headers = self._token_request_parts(request_id)
            return self._http.build_request("POST", self.token_url, data=form, headers=headers)

        # Decision: the token request is retried like a safe request (see module docstring): a repeat of a
        # client_credentials grant has no side effect, and build() signs a fresh assertion per attempt.
        response = send_with_retry(
            self._http, build, policy=self._retry, retry_eligible=True, token_endpoint=True, sleep=self._sleep
        )
        return self._accept(response, started)

    def revoke(self) -> None:
        """Revoke the cached token at the server (RFC 7009) and forget it."""
        with self._lock:
            token = self._token
            self._token = None
        if token is None:
            return
        request_id = new_request_id()

        def build() -> httpx.Request:
            form, headers = self._revoke_parts(token.value, request_id)
            return self._http.build_request("POST", self.revoke_url, data=form, headers=headers)

        send_with_retry(
            self._http, build, policy=self._retry, retry_eligible=True, token_endpoint=True, sleep=self._sleep
        )


class AsyncTokenManager(_TokenBase):
    """The asyncio twin of :class:`TokenManager`. Use one instance per event loop."""

    def __init__(
        self,
        *,
        base_url: str,
        auth: ClientAuthentication,
        http: httpx.AsyncClient,
        scopes: Sequence[str] | None = None,
        retry: RetryPolicy | None = None,
        refresh_margin: float = DEFAULT_REFRESH_MARGIN_SECONDS,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
        user_agent: str,
    ) -> None:
        super().__init__(
            base_url=base_url,
            auth=auth,
            scopes=scopes,
            retry=retry or RetryPolicy(),
            refresh_margin=refresh_margin,
            clock=clock,
            user_agent=user_agent,
        )
        self._http = http
        self._sleep = sleep
        self._lock = asyncio.Lock()

    async def get_token(self) -> str:
        token = self._token
        if token is not None and self._fresh(token):
            return token.value
        async with self._lock:
            token = self._token
            if token is not None and self._fresh(token):
                return token.value
            return (await self._fetch()).value

    async def invalidate(self, token: str | None = None) -> None:
        async with self._lock:
            self._drop(token)

    async def _fetch(self) -> AccessToken:
        started = self._clock()
        request_id = new_request_id()  # one per token request, reused by its retries

        async def build() -> httpx.Request:
            form, headers = self._token_request_parts(request_id)
            return self._http.build_request("POST", self.token_url, data=form, headers=headers)

        response = await async_send_with_retry(
            self._http, build, policy=self._retry, retry_eligible=True, token_endpoint=True, sleep=self._sleep
        )
        return self._accept(response, started)

    async def revoke(self) -> None:
        async with self._lock:
            token = self._token
            self._token = None
        if token is None:
            return
        request_id = new_request_id()

        async def build() -> httpx.Request:
            form, headers = self._revoke_parts(token.value, request_id)
            return self._http.build_request("POST", self.revoke_url, data=form, headers=headers)

        await async_send_with_retry(
            self._http, build, policy=self._retry, retry_eligible=True, token_endpoint=True, sleep=self._sleep
        )
