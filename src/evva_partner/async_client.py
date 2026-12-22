"""The asyncio client — the same surface as :mod:`evva_partner.client`, awaited.

    async with AsyncEvvaPartnerClient(base_url=..., auth=PrivateKeyJwt(...)) as client:
        me = await client.app.me()
        async for message in client.messages.iter_after(creator_id, conversation_id, after=last_seen):
            ...

The realtime client (:mod:`evva_partner.realtime`) and the async feed consumer use this client's token
manager, so one application identity drives REST, the durable feed and the WebSocket.
"""

from __future__ import annotations

import asyncio
import builtins
import time
from collections.abc import AsyncIterator, Awaitable, Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import asynccontextmanager, suppress
from datetime import date, datetime
from typing import Any, cast
from urllib.parse import parse_qs, urlsplit

import httpx

from . import _ops as ops
from . import contract, polling
from . import schemas as _s
from ._common import (
    UploadResult,
    check_idempotency_key,
    multipart_layout,
    normalize_base_url,
    parse_upload_created,
    parse_upload_finalized,
    put_headers,
    realtime_url_for,
    signed_part_urls,
)
from ._generated.operations import AsyncOperations
from ._http import (
    async_send_with_retry,
    decode_json,
    new_idempotency_key,
    new_request_id,
    note_deprecation,
    user_agent,
    validate_request_id,
)
from ._opspec import CallOptions, extra_headers
from .auth import AsyncTokenManager, ClientAuthentication
from .client import _message
from .errors import (
    ApiError,
    ConflictError,
    EvvaError,
    LeaseLostError,
    NetworkError,
    UploadError,
    approval_required,
)
from .events.model import Event
from .leases import HeldLease, LeaseRegistry, lease_ttl_seconds
from .models import (
    Account,
    Application,
    Authorship,
    BuyerConversationOpened,
    BuyerInterestDetail,
    BuyerInterestSummary,
    Capabilities,
    Conversation,
    FetchGrant,
    JSONObject,
    Lease,
    MediaAsset,
    Message,
    MessageStatus,
    SandboxSimulation,
)
from .pagination import AsyncOffsetPaginator, AsyncPaginator, Page, parse_page
from .retry import RetryPolicy, is_retry_eligible
from .uploads import (
    DEFAULT_CHUNK_SIZE,
    AsyncUploadSource,
    PreparedUpload,
    aiter_parts,
    kind_for,
    prepare,
)

Timeout = float | httpx.Timeout | None

_END = object()


def _bytes_body(data: bytes) -> Callable[[], AsyncIterator[bytes]]:
    """A replayable async body of one in-memory part."""

    async def body() -> AsyncIterator[bytes]:
        yield data

    return body


def _async_chunks(prepared: PreparedUpload) -> Callable[[], AsyncIterator[bytes]]:
    """A body factory for httpx.AsyncClient: async sources as-is, sync ones read off the event loop."""
    if prepared.open_async_chunks is not None:
        return prepared.open_async_chunks
    open_chunks = prepared.open_chunks
    if open_chunks is None:  # pragma: no cover - prepare() always sets one of the two
        raise UploadError("upload source has no body")
    sync_open: Callable[[], Iterator[bytes]] = open_chunks

    async def from_thread() -> AsyncIterator[bytes]:
        iterator = await asyncio.to_thread(sync_open)
        while True:
            chunk = await asyncio.to_thread(next, iterator, _END)
            if chunk is _END:
                return
            yield cast(bytes, chunk)

    return from_thread


class AsyncEvvaPartnerClient:
    """Asyncio EVVA Partner API client. Use ``async with`` or call :meth:`aclose`."""

    def __init__(
        self,
        *,
        base_url: str,
        auth: ClientAuthentication,
        scopes: Sequence[str] | None = None,
        timeout: float | httpx.Timeout = 30.0,
        retry: RetryPolicy | None = None,
        refresh_margin: float = 60.0,
        http_client: httpx.AsyncClient | None = None,
        user_agent_extra: str | None = None,
        allow_insecure_http: bool = False,
        realtime_url: str | None = None,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self.base_url = normalize_base_url(base_url, allow_insecure_http=allow_insecure_http)
        self.realtime_url = realtime_url or realtime_url_for(self.base_url)
        self._allow_insecure_http = allow_insecure_http
        self._owns_http = http_client is None
        self._http = http_client or httpx.AsyncClient(timeout=timeout, follow_redirects=False)
        self._retry = retry or RetryPolicy()
        self._sleep = sleep
        self._deprecations_warned: set[str] = set()
        self.user_agent = user_agent(user_agent_extra)
        self.tokens = AsyncTokenManager(
            base_url=self.base_url,
            auth=auth,
            http=self._http,
            scopes=scopes,
            retry=self._retry,
            refresh_margin=refresh_margin,
            sleep=sleep,
            user_agent=self.user_agent,
        )
        self.app = App(self)
        self.accounts = Accounts(self)
        self.conversations = Conversations(self)
        self.messages = Messages(self)
        self.paid_messages = PaidMessages(self)
        self.subscribers = Subscribers(self)
        self.fan_lists = FanLists(self)
        self.buyer_interest = BuyerInterest(self)
        self.media = Media(self)
        self.mass_messages = MassMessages(self)
        self.content = Content(self)
        self.profile = Profile(self)
        self.automations = Automations(self)
        self.leases = Leases(self)
        self.events = Events(self)
        self.bulk = Bulk(self)
        self.sandbox = Sandbox(self)
        #: EVERY operation an application may call (all of openapi.yaml's operations open to applications),
        #: one typed method each — generated from the spec (scripts/generate_contract.py). The
        #: resources above are the hand-written helpers for the common flows; both send through the same
        #: transport (auth, request ids, idempotency keys, retries, typed errors, 202 APPROVAL_REQUIRED).
        self.operations = AsyncOperations(_Transport(self))
        #: Typed polling for the statuses that have no event: media processing, AI jobs,
        #: scheduled posts. Prefer the durable feed / realtime / webhooks wherever an event exists.
        self.waits = Waits(self)

    async def aclose(self) -> None:
        if self._owns_http:
            await self._http.aclose()

    async def __aenter__(self) -> AsyncEvvaPartnerClient:
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.aclose()

    def __repr__(self) -> str:
        return f"AsyncEvvaPartnerClient(base_url={self.base_url!r}, client_id={self.tokens.client_id!r})"

    async def _exchange(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, str] | None = None,
        json: Any = None,
        headers: Mapping[str, str] | None = None,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        request_id: str | None = None,
        timeout: Timeout = None,
        authenticated: bool = True,
        accept: str = "application/json",
    ) -> tuple[httpx.Response, str]:
        """One logical call (headers, token, retries within policy) -> the 2xx response and its request id."""
        if not path.startswith("/"):
            raise ValueError("path must start with '/'")
        method = method.upper()
        rid = validate_request_id(request_id) if request_id else new_request_id()
        key = check_idempotency_key(idempotency_key) if idempotency_key else None
        extra = extra_headers(headers)
        url = self.base_url + path
        used: list[str] = []

        async def build() -> httpx.Request:
            request_headers = {
                contract.H_USER_AGENT: self.user_agent,
                "Accept": accept,
                contract.H_REQUEST_ID: rid,
            }
            if key is not None:
                request_headers[contract.H_IDEMPOTENCY_KEY] = key
            if approval_id is not None:
                request_headers[contract.H_APPROVAL_ID] = approval_id
            request_headers.update(extra)
            if authenticated:
                token = await self.tokens.get_token()
                used.append(token)
                request_headers[contract.H_AUTHORIZATION] = f"Bearer {token}"
            return self._http.build_request(
                method,
                url,
                params=dict(params) if params else None,
                json=json,
                headers=request_headers,
                timeout=httpx.USE_CLIENT_DEFAULT if timeout is None else timeout,
            )

        async def reauth() -> None:
            await self.tokens.invalidate(used[-1] if used else None)

        response = await async_send_with_retry(
            self._http,
            build,
            policy=self._retry,
            retry_eligible=is_retry_eligible(method, has_idempotency_key=key is not None),
            request_id=rid,
            reauth=reauth if authenticated else None,
            sleep=self._sleep,
        )
        note_deprecation(response, method, path, self._deprecations_warned)
        return response, rid

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, str] | None = None,
        json: Any = None,
        headers: Mapping[str, str] | None = None,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        request_id: str | None = None,
        timeout: Timeout = None,
        authenticated: bool = True,
    ) -> Any:
        """See :meth:`EvvaPartnerClient.request` — identical semantics, awaited."""
        response, rid = await self._exchange(
            method,
            path,
            params=params,
            json=json,
            headers=headers,
            idempotency_key=idempotency_key,
            approval_id=approval_id,
            request_id=request_id,
            timeout=timeout,
            authenticated=authenticated,
        )
        body = decode_json(response)
        # A 202 APPROVAL_REQUIRED did nothing — raise it, never return it as a success.
        pending = approval_required(
            response.status_code,
            body,
            request_id=response.headers.get(contract.H_REQUEST_ID) or rid,
            idempotency_key=idempotency_key,
        )
        if pending is not None:
            raise pending
        return body

    async def request_bytes(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, str] | None = None,
        headers: Mapping[str, str] | None = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> bytes:
        """Send one API request whose success body is bytes (``application/octet-stream``) and return them."""
        response, _ = await self._exchange(
            method,
            path,
            params=params,
            headers=headers,
            request_id=request_id,
            timeout=timeout,
            accept="application/octet-stream, */*",
        )
        return response.content

    async def _call(
        self,
        op: ops.Op,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        request_id: str | None = None,
        timeout: Timeout = None,
        headers: Mapping[str, str] | None = None,
    ) -> Any:
        # Under a lease this client holds, every fenced write carries the lease's CURRENT token — helpers and
        # client.operations alike; a lost lease raises LeaseLostError here, before anything is sent.
        op = ops.with_lease_tokens(op, self.leases.token_for)
        # An Idempotency-Key only where the spec declares the header (the caller's, else a
        # fresh UUID v4 reused by every retry); without it the call is attempted once and never retried.
        if op.idempotent:
            key: str | None = idempotency_key or new_idempotency_key()
        elif idempotency_key is not None:
            raise ValueError(f"{op.operation_id} declares no Idempotency-Key; it is attempted once")
        else:
            key = None
        try:
            result = await self.request(
                op.method,
                op.path,
                params=op.params,
                json=op.json,
                headers=headers,
                idempotency_key=key,
                approval_id=approval_id,
                request_id=request_id,
                timeout=timeout,
            )
        except ApiError as exc:
            # A fenced write refused 409 STALE_FENCING_TOKEN / LEASE_HELD ends the hold whose token it
            # carried — later writes under it are refused locally and no release is sent for it.
            self.leases._registry.note_refusal(op, exc.code)
            raise
        if op.operation_id == "bulkSendMessages":
            self.leases._registry.note_bulk_result(op, result)
        return result

    async def _page(self, op: ops.Op, items_key: str) -> Page[Any]:
        return parse_page(await self._call(op), items_key)

    async def _put_upload(
        self,
        url: str,
        headers: dict[str, str],
        chunks: Callable[[], AsyncIterator[bytes]],
        replayable: bool,
        timeout: Timeout,
    ) -> None:
        async def build() -> httpx.Request:
            return self._http.build_request(
                "PUT",
                url,
                content=chunks(),
                headers=headers,
                timeout=httpx.USE_CLIENT_DEFAULT if timeout is None else timeout,
            )

        try:
            await async_send_with_retry(
                self._http, build, policy=self._retry, retry_eligible=replayable, sleep=self._sleep
            )
        except ApiError as exc:
            raise UploadError(f"storage refused the upload (HTTP {exc.status})") from exc
        except NetworkError as exc:
            raise UploadError(f"upload transfer failed: {exc.message}") from exc


class _Transport:
    """Executes the generated ``client.operations`` methods through the client (see ``_opspec.Transport``)."""

    def __init__(self, client: AsyncEvvaPartnerClient) -> None:
        self._c = client

    async def call(
        self,
        operation_id: str,
        ids: Mapping[str, str | int],
        query: Mapping[str, object] | None,
        body: object,
        options: CallOptions,
    ) -> Any:
        return await self._c._call(
            ops.operation_request(operation_id, ids, query, body),
            idempotency_key=options.idempotency_key,
            approval_id=options.approval_id,
            request_id=options.request_id,
            timeout=options.timeout,
            headers=options.headers,
        )

    async def call_bytes(
        self,
        operation_id: str,
        ids: Mapping[str, str | int],
        query: Mapping[str, object] | None,
        options: CallOptions,
    ) -> bytes:
        op = ops.operation_request(operation_id, ids, query, None)
        return await self._c.request_bytes(
            op.method,
            op.path,
            params=op.params,
            headers=options.headers,
            request_id=options.request_id,
            timeout=options.timeout,
        )


class _Resource:
    def __init__(self, client: AsyncEvvaPartnerClient) -> None:
        self._c = client


class App(_Resource):
    async def me(self) -> Application:
        """``GET /app/me`` — this application, its agency, environment, scopes and quotas."""
        return cast(Application, await self._c._call(ops.app_me()))

    async def capabilities(self) -> Capabilities:
        """``GET /app/capabilities`` — API versions, available operations, limits."""
        return cast(Capabilities, await self._c._call(ops.app_capabilities()))


class Accounts(_Resource):
    async def list(self) -> builtins.list[Account]:
        """The creators assigned to this application."""
        body = await self._c._call(ops.accounts_list())
        items = body.get(contract.F_ITEMS) if isinstance(body, dict) else None
        return cast("list[Account]", items if isinstance(items, list) else [])


class Conversations(_Resource):
    async def list(
        self,
        creator_id: str,
        *,
        cursor: str | None = None,
        take: int | None = None,
    ) -> Page[Conversation]:
        """One page of the creator's conversations (``listConversations``): ``cursor`` is the previous
        page's ``nextCursor``, ``take`` the page size. Filters and views:
        ``client.operations.list_conversations``."""
        return await self._c._page(
            ops.conversations_list(creator_id, cursor=cursor, take=take),
            contract.F_ITEMS,
        )

    def iter(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        cursor: str | None = None,
    ) -> AsyncPaginator[Conversation]:
        """Every conversation, across pages (follows ``nextCursor``)."""
        return AsyncPaginator(lambda c: self.list(creator_id, cursor=c, take=take), cursor)

    async def context(self, creator_id: str, conversation_id: str) -> JSONObject:
        """Minimal buyer context (pairwise pseudonym, label, subscriber tier)."""
        return cast(JSONObject, await self._c._call(ops.conversation_context(creator_id, conversation_id)))

    async def mark_read(self, creator_id: str, conversation_id: str) -> JSONObject:
        """Mark the conversation read for the creator (``markConversationRead``).

        Answers ``{id, lastMessageAt, unreadCount}``; an application's read moves the unread watermark only.
        """
        return cast(JSONObject, await self._c._call(ops.conversation_mark_read(creator_id, conversation_id)))


class Messages(_Resource):
    async def list(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        before: str | None = None,
        limit: int | None = None,
    ) -> Page[Message]:
        """One page of history (``listMessages``), newest first: ``before`` walks back. Read forward with
        :meth:`iter_after`."""
        return await self._c._page(
            ops.messages_list(creator_id, conversation_id, before=before, limit=limit),
            contract.F_MESSAGES,
        )

    def iter_history(
        self, creator_id: str, conversation_id: str, *, before: str | None = None, limit: int | None = None
    ) -> AsyncPaginator[Message]:
        """Newest to oldest, starting below ``before`` (or the newest message)."""
        return AsyncPaginator(lambda c: self.list(creator_id, conversation_id, before=c, limit=limit), before)

    def iter_after(
        self, creator_id: str, conversation_id: str, *, cursor: str, limit: int | None = None
    ) -> AsyncPaginator[Message]:
        """Oldest to newest after ``cursor`` — catching up a conversation (``listMessagesAfter``: ``GET
        …/messages/after?cursor=``, following each page's ``newer`` until it is null). ``cursor`` is a
        ``nextCursor`` of :meth:`list`, the ``newer`` of the message window, or a ``newer`` you kept."""
        return self._c.operations.iter_list_messages_after(
            creator_id, conversation_id, cursor=cursor, limit=limit
        )

    async def send_text(
        self,
        creator_id: str,
        conversation_id: str,
        text: str,
        *,
        authorship: Authorship = contract.DEFAULT_AUTHORSHIP,
        operator_ref: str | None = None,
        reply_to_message_ref: str | None = None,
        expected_last_message_id: str | None = None,
        fencing_token: str | int | None = None,
        view_once: bool | None = None,
        expires_at: datetime | str | None = None,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
    ) -> Message:
        """Send text. ``expected_last_message_id`` makes it conditional (409 if the thread moved on).

        Authorship is DECLARED: ``AI_AUTOMATED`` (default; scope ``write:messages:automated``),
        or a live operator in your CRM — ``HUMAN_AUTHORED`` / ``AI_DRAFTED_HUMAN_SENT`` with ``operator_ref=``
        (their opaque id; scope ``write:messages:operator``). The buyer sees an ordinary creator message
        either way.
        """
        return _message(
            await self._c._call(
                ops.send_message(
                    creator_id,
                    conversation_id,
                    text=text,
                    authorship=authorship,
                    operator_ref=operator_ref,
                    reply_to_message_ref=reply_to_message_ref,
                    expected_last_message_id=expected_last_message_id,
                    fencing_token=fencing_token,
                    view_once=view_once,
                    expires_at=expires_at,
                ),
                idempotency_key=idempotency_key,
                approval_id=approval_id,
            )
        )

    async def send_media(
        self,
        creator_id: str,
        conversation_id: str,
        media_asset_ids: Sequence[str],
        *,
        text: str | None = None,
        authorship: Authorship = contract.DEFAULT_AUTHORSHIP,
        operator_ref: str | None = None,
        reply_to_message_ref: str | None = None,
        expected_last_message_id: str | None = None,
        fencing_token: str | int | None = None,
        view_once: bool | None = None,
        expires_at: datetime | str | None = None,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
    ) -> Message:
        """Send Vault media (asset ids from :meth:`Media.upload` or :meth:`Media.list_assets`)."""
        return _message(
            await self._c._call(
                ops.send_message(
                    creator_id,
                    conversation_id,
                    text=text,
                    media_asset_ids=media_asset_ids,
                    authorship=authorship,
                    operator_ref=operator_ref,
                    reply_to_message_ref=reply_to_message_ref,
                    expected_last_message_id=expected_last_message_id,
                    fencing_token=fencing_token,
                    view_once=view_once,
                    expires_at=expires_at,
                ),
                idempotency_key=idempotency_key,
                approval_id=approval_id,
            )
        )

    async def edit(
        self,
        creator_id: str,
        conversation_id: str,
        message_id: str,
        *,
        body: str | None,
        expected_revision: int,
        fencing_token: str | int | None = None,
    ) -> JSONObject:
        """Edit one of this application's messages at ``expected_revision`` (``editMessage``).

        Under a lease this client holds, the lease's current fencing token is attached automatically. While
        staff (or another holder) holds the conversation the edit is refused
        (:class:`~evva_partner.errors.LeaseHeldError`).
        """
        op = ops.edit_message(
            creator_id,
            conversation_id,
            message_id,
            body=body,
            expected_revision=expected_revision,
            fencing_token=fencing_token,
        )
        return cast(JSONObject, await self._c._call(op))

    async def retract(
        self,
        creator_id: str,
        conversation_id: str,
        message_id: str,
        *,
        fencing_token: str | int | None = None,
    ) -> None:
        """Withdraw one of this application's messages (``retractMessage``; repeating it is a no-op).

        Under a lease this client holds, the lease's current fencing token is attached automatically. While
        staff (or another holder) holds the conversation the retract is refused
        (:class:`~evva_partner.errors.LeaseHeldError`).
        """
        await self._c._call(
            ops.retract_message(creator_id, conversation_id, message_id, fencing_token=fencing_token)
        )

    async def status(self, creator_id: str, conversation_id: str, message_id: str) -> MessageStatus:
        """The real status of one message: ``receipt`` (sent / delivered / read) and ``paid``."""
        return cast(
            MessageStatus, await self._c._call(ops.message_status(creator_id, conversation_id, message_id))
        )


class PaidMessages(_Resource):
    """PPV (conditional for applications). Body = openapi ``SendPaidMessageRequest``.

    ``price_minor`` is whole minor units (``500`` = $5.00), sent as a decimal string; ``media`` items are
    asset ids or ``{"mediaAssetId": ..., "freeSample": True}``. Money moves only when the buyer unlocks. Over
    the agency's limit an application's send answers 202 APPROVAL_REQUIRED
    (:class:`~evva_partner.ApprovalRequiredError`): re-send with ``approval_id=``. The send declares
    authorship and coordinates like :meth:`Messages.send_text`: under a lease this client holds, the lease's
    current fencing token is attached automatically.
    """

    async def send(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        price_minor: int | str,
        currency: str = "USD",
        media: Sequence[str | Mapping[str, Any]],
        text: str | None = None,
        blur_preview: bool | None = None,
        view_once: bool | None = None,
        expires_at: datetime | str | None = None,
        authorship: Authorship = contract.DEFAULT_AUTHORSHIP,
        operator_ref: str | None = None,
        expected_last_message_id: str | None = None,
        fencing_token: str | int | None = None,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
    ) -> Message:
        op = ops.send_paid_message(
            creator_id,
            conversation_id,
            authorship=authorship,
            operator_ref=operator_ref,
            expected_last_message_id=expected_last_message_id,
            fencing_token=fencing_token,
            price_minor=price_minor,
            currency=currency,
            text=text,
            media=media,
            blur_preview=blur_preview,
            view_once=view_once,
            expires_at=expires_at,
        )
        return _message(await self._c._call(op, idempotency_key=idempotency_key, approval_id=approval_id))

    async def quote(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        price_minor: int | str,
        currency: str = "USD",
        media: Sequence[str | Mapping[str, Any]],
        text: str | None = None,
        blur_preview: bool | None = None,
        view_once: bool | None = None,
        expires_at: datetime | str | None = None,
    ) -> JSONObject:
        """``quotePaidMessage``: ``{quote}``; informational, the ledger at unlock time decides."""
        op = ops.quote_paid_message(
            creator_id,
            conversation_id,
            price_minor=price_minor,
            currency=currency,
            text=text,
            media=media,
            blur_preview=blur_preview,
            view_once=view_once,
            expires_at=expires_at,
        )
        return cast(JSONObject, await self._c._call(op))

    async def quote_creator_price(
        self,
        creator_id: str,
        *,
        price_minor: int | str,
        currency: str = "USD",
        media: Sequence[str | Mapping[str, Any]],
        text: str | None = None,
        blur_preview: bool | None = None,
        view_once: bool | None = None,
        expires_at: datetime | str | None = None,
    ) -> JSONObject:
        """``quoteCreatorPaidPrice``: the creator-level quote, without a conversation."""
        op = ops.quote_creator_paid_price(
            creator_id,
            price_minor=price_minor,
            currency=currency,
            text=text,
            media=media,
            blur_preview=blur_preview,
            view_once=view_once,
            expires_at=expires_at,
        )
        return cast(JSONObject, await self._c._call(op))


class Subscribers(_Resource):
    async def list(
        self, creator_id: str, *, skip: int | None = None, take: int | None = None
    ) -> Page[JSONObject]:
        """One page of active subscribers (``listSubscribers``, offset-paged: ``skip`` + ``take``;
        ``Page.total`` is the count)."""
        return await self._c._page(ops.subscribers_list(creator_id, skip=skip, take=take), contract.F_ITEMS)

    def iter(
        self, creator_id: str, *, skip: int | None = None, take: int | None = None
    ) -> AsyncOffsetPaginator[JSONObject]:
        """Every active subscriber, page after page (``skip`` advances by the rows received)."""
        return AsyncOffsetPaginator(lambda s: self.list(creator_id, skip=s, take=take), skip, take)


class FanLists(_Resource):
    async def list(self, creator_id: str) -> JSONObject:
        return cast(JSONObject, await self._c._call(ops.fan_lists_list(creator_id)))

    async def get(
        self, creator_id: str, list_key: str, *, cursor: str | None = None, limit: int | None = None
    ) -> Page[JSONObject]:
        return await self._c._page(
            ops.fan_list_get(creator_id, list_key, cursor=cursor, limit=limit), contract.F_ITEMS
        )


class BuyerInterest(_Resource):
    """Buyers who showed interest in a creator, and the first contact (scope ``read:buyer_interest``).

    Interest is a signed-in buyer opening the creator's profile, following or unfollowing, liking a post or a
    comment, saving a post or commenting (``contract.BUYER_INTEREST_SIGNALS``); each buyer is named by this
    application's pairwise ``buyerRef`` — the same value the ``buyer.interest`` event carries
    (:attr:`Event.buyer_interest <evva_partner.Event.buyer_interest>`). A buyer who turned off sharing their
    activity is never listed. Every instant is rounded down to the start of its UTC hour.
    """

    async def list(
        self,
        creator_id: str,
        *,
        since: datetime | date | str | None = None,
        signal: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
    ) -> Page[BuyerInterestSummary]:
        """One page of buyer summaries, newest interest first (``listBuyerInterest``).

        ``since`` starts the window (an aware ``datetime``, a ``date`` or the API's string; at most 30 days
        back, 7 by default); ``signal`` keeps only buyers with that signal and counts it alone; ``limit`` is
        1-100 (50 by default). A page can be short, even empty, while ``next_cursor`` is set: keep reading
        (:meth:`iter` does). Each summary's ``contact`` says beforehand whether :meth:`open_conversation`
        would be accepted.
        """
        return await self._c._page(
            ops.buyer_interest_list(creator_id, since=since, signal=signal, cursor=cursor, limit=limit),
            contract.F_ITEMS,
        )

    def iter(
        self,
        creator_id: str,
        *,
        since: datetime | date | str | None = None,
        signal: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
    ) -> AsyncPaginator[BuyerInterestSummary]:
        """Every buyer summary of the window, across pages (follows ``nextCursor`` until it is ``None``)."""
        return AsyncPaginator(
            lambda c: self.list(creator_id, since=since, signal=signal, cursor=c, limit=limit), cursor
        )

    async def get(
        self, creator_id: str, buyer_ref: str, *, since: datetime | date | str | None = None
    ) -> BuyerInterestDetail:
        """One buyer's interest (``getBuyerInterest``): ``{interest, days}`` — the summary plus a count per
        UTC day and signal, newest day first. A buyer the reference does not resolve to, who turned off
        sharing their activity or showed no interest in the window is ``NotFoundError`` alike."""
        op = ops.buyer_interest_get(creator_id, buyer_ref, since=since)
        return cast(BuyerInterestDetail, await self._c._call(op))

    async def open_conversation(self, creator_id: str, buyer_ref: str) -> BuyerConversationOpened:
        """Open the creator's first conversation with a buyer who recently showed interest
        (``openBuyerConversation``; scopes ``read:buyer_interest`` and ``write:messages``).

        Answers ``{conversationId, opened, coldContact}``; an existing conversation comes back with both
        flags ``False`` and uses no daily limit. Opening sends nothing: send the first message with
        ``client.messages.send_text`` (every rule of an ordinary send applies). Attempted once, never retried
        (no ``Idempotency-Key``; repeating it returns the same conversation). Refusals — nothing was opened:
        :class:`~evva_partner.ConflictError` ``409 BUYER_NOT_CONTACTABLE`` (``reason``, one of
        ``contract.BUYER_CONTACT_REFUSALS``) and :class:`~evva_partner.RateLimitedError`
        ``429 COLD_CONTACT_LIMIT_REACHED`` (``retry_after``).
        """
        op = ops.buyer_conversation_open(creator_id, buyer_ref)
        return cast(BuyerConversationOpened, await self._c._call(op))


class Media(_Resource):
    async def list_assets(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        library: str | None = None,
        kind: str | None = None,
    ) -> Page[MediaAsset]:
        """One page of the Vault (``listMediaAssets``, offset-paged: ``skip`` + ``take``; ``Page.total`` is
        the count). Album and tag filters: ``client.operations.list_media_assets``."""
        return await self._c._page(
            ops.media_assets_list(creator_id, skip=skip, take=take, library=library, kind=kind),
            contract.F_ITEMS,
        )

    def iter_assets(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        library: str | None = None,
        kind: str | None = None,
    ) -> AsyncOffsetPaginator[MediaAsset]:
        """Every Vault asset, page after page (``skip`` advances by the assets received)."""
        return AsyncOffsetPaginator(
            lambda s: self.list_assets(creator_id, skip=s, take=take, library=library, kind=kind), skip, take
        )

    async def upload(
        self,
        creator_id: str,
        source: AsyncUploadSource,
        *,
        mime_type: str,
        kind: str | None = None,
        size_bytes: int | None = None,
        sha256: str | None = None,
        library: str | None = None,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        put_timeout: Timeout = None,
        resumable: bool = False,
    ) -> UploadResult:
        """Upload bytes into the creator's Vault: create session -> PUT to the returned URL -> finalize.

        ``source`` may be bytes, a path, a binary file, an iterable or an async iterable of byte chunks; see
        :mod:`evva_partner.uploads` for which sources are streamed and which can be retried.

        ``resumable=True`` declares ``supportsResumable``: a large file may then get a MULTIPART
        session — part URLs are signed in batches of 64, each part (exactly ``partSizeBytes`` but the last,
        held in memory one at a time so a failed part is retried even from a single-pass source) is PUT to
        storage, and the session is finalized; any failure aborts the session (``abortUploadSession``) before
        raising.
        """
        # Hashing a file is blocking I/O: done off the event loop.
        prepared = await asyncio.to_thread(
            prepare, source, size_bytes=size_bytes, sha256=sha256, chunk_size=chunk_size
        )
        created = await self._c._call(
            ops.media_upload_create(
                creator_id,
                kind=kind or kind_for(mime_type),
                mime_type=mime_type,
                size_bytes=prepared.size_bytes,
                sha256=prepared.sha256,
                library=library,
                supports_resumable=resumable,
            ),
        )
        session_id, descriptor = parse_upload_created(
            created, allow_insecure_http=self._c._allow_insecure_http
        )
        if descriptor.get("method") == contract.UPLOAD_METHOD_MULTIPART:
            await self._upload_parts(
                creator_id, session_id, cast("dict[str, Any]", descriptor), prepared, put_timeout
            )
        else:
            await self._c._put_upload(
                descriptor["url"],
                put_headers(descriptor, prepared.size_bytes),
                _async_chunks(prepared),
                prepared.replayable,
                put_timeout,
            )
        finalized = await self._c._call(ops.media_upload_finalize(creator_id, session_id))
        return parse_upload_finalized(finalized, session_id)

    async def _upload_parts(
        self,
        creator_id: str,
        session_id: str,
        descriptor: dict[str, Any],
        prepared: PreparedUpload,
        put_timeout: Timeout,
    ) -> None:
        """The MULTIPART body of :meth:`upload`. Parts go up one at a time, in order."""
        size, count = multipart_layout(descriptor)
        urls: dict[int, tuple[str, float]] = {}
        try:
            async for number, data in aiter_parts(
                _async_chunks(prepared)(), total=prepared.size_bytes, part_size=size, part_count=count
            ):
                url_deadline = urls.get(number)
                # A URL about to expire is signed again: re-signing a part and re-sending it is a retry.
                if url_deadline is None or url_deadline[1] - time.monotonic() < 5.0:
                    batch = list(range(number, min(count, number + contract.SIGN_PARTS_MAX - 1) + 1))
                    signed = await self._c.operations.sign_upload_parts(
                        creator_id,
                        session_id,
                        {"partNumbers": batch},
                    )
                    urls.update(
                        signed_part_urls(
                            signed, allow_insecure_http=self._c._allow_insecure_http, now=time.monotonic()
                        )
                    )
                    if number not in urls:
                        raise UploadError(f"signUploadParts returned no URL for part {number}")
                part = data
                await self._c._put_upload(
                    urls[number][0],
                    {"Content-Length": str(len(part))},
                    _bytes_body(part),
                    True,
                    put_timeout,
                )
        except Exception:
            with suppress(EvvaError):
                await self._c.operations.abort_upload_session(creator_id, session_id)
            raise

    async def fetch_grant(self, creator_id: str, media_asset_id: str, *, role: str) -> FetchGrant:
        """A short-lived grant to read ONE rendition (``role``, never ``original``) of an asset.

        ``url`` is an API path (``…/bytes?grant=…``) redeemed with the same credential — :meth:`download` does
        both steps.
        """
        return cast(
            FetchGrant,
            await self._c._call(ops.media_fetch_grant(creator_id, media_asset_id, role=role)),
        )

    async def download(self, creator_id: str, media_asset_id: str, *, role: str) -> bytes:
        """The bytes of one rendition: ``createMediaFetchGrant`` then ``fetchMediaAssetBytes`` (streamed by
        the
        API — never a storage URL)."""
        grant = await self.fetch_grant(creator_id, media_asset_id, role=role)
        token = parse_qs(urlsplit(grant["url"]).query).get(contract.Q_GRANT, [""])[0]
        if not token:
            raise UploadError("the fetch grant carries no grant token")
        return await self._c.operations.fetch_media_asset_bytes(creator_id, media_asset_id, grant=token)


class Content(_Resource):
    """A creator's posts.

    The TypeScript ``content``, Go ``Content`` and PHP SDKs offer the same calls; bodies and answers pass
    through as JSON. Setting a price (``priceCents``, ``isGated``, ``currency``) needs action approval: it may
    raise :class:`~evva_partner.ApprovalRequiredError` — re-send with ``approval_id=``.
    """

    async def list(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        status: str | None = None,
    ) -> JSONObject:
        return cast(
            JSONObject, await self._c._call(ops.content_list(creator_id, skip=skip, take=take, status=status))
        )

    async def create(
        self,
        creator_id: str,
        body: Mapping[str, Any],
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
    ) -> JSONObject:
        op = ops.content_create(creator_id, body)
        return cast(
            JSONObject, await self._c._call(op, idempotency_key=idempotency_key, approval_id=approval_id)
        )

    async def update(
        self,
        creator_id: str,
        content_id: str,
        body: Mapping[str, Any],
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
    ) -> JSONObject:
        op = ops.content_update(creator_id, content_id, body)
        return cast(
            JSONObject, await self._c._call(op, idempotency_key=idempotency_key, approval_id=approval_id)
        )

    async def attach_media(self, creator_id: str, content_id: str, media_asset_id: str) -> JSONObject:
        return cast(
            JSONObject,
            await self._c._call(ops.content_attach_media(creator_id, content_id, media_asset_id)),
        )


class Profile(_Resource):
    """The creator's public profile.

    The handle is read-only for applications; creators are keyed by ``creatorId``.
    """

    async def get(self, creator_id: str) -> JSONObject:
        return cast(JSONObject, await self._c._call(ops.profile_get(creator_id)))

    async def update(
        self, creator_id: str, body: Mapping[str, Any], *, idempotency_key: str | None = None
    ) -> JSONObject:
        return cast(
            JSONObject,
            await self._c._call(ops.profile_update(creator_id, body), idempotency_key=idempotency_key),
        )


class MassMessages(_Resource):
    """Broadcasts. Creating and queueing one DECLARES authorship (``AI_AUTOMATED`` by default, or a person's
    with ``operator_ref=``); a price needs action approval (:class:`~evva_partner.ApprovalRequiredError`)."""

    async def list(self, creator_id: str, *, skip: int | None = None, take: int | None = None) -> JSONObject:
        """Offset paging (skip/take); the body is returned as-is (same as the TypeScript SDK)."""
        op = ops.mass_messages_list(creator_id, skip=skip, take=take)
        return cast(JSONObject, await self._c._call(op))

    async def create(
        self,
        creator_id: str,
        *,
        text: str,
        media_asset_ids: Sequence[str] = (),
        segment_criteria: Mapping[str, Any] | None = None,
        scheduled_at: datetime | str | None = None,
        authorship: Authorship = contract.DEFAULT_AUTHORSHIP,
        operator_ref: str | None = None,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
    ) -> JSONObject:
        op = ops.mass_message_create(
            creator_id,
            text=text,
            media_asset_ids=media_asset_ids,
            segment_criteria=segment_criteria,
            scheduled_at=scheduled_at,
            authorship=authorship,
            operator_ref=operator_ref,
        )
        return cast(
            JSONObject, await self._c._call(op, idempotency_key=idempotency_key, approval_id=approval_id)
        )

    async def queue(
        self,
        creator_id: str,
        mass_message_id: str,
        *,
        authorship: Authorship = contract.DEFAULT_AUTHORSHIP,
        operator_ref: str | None = None,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
    ) -> JSONObject:
        """Start delivery, declaring who presses send. A broadcast skips a recipient whose conversation staff
        holds (skip reason ``CONVERSATION_HELD``)."""
        op = ops.mass_message_queue(
            creator_id, mass_message_id, authorship=authorship, operator_ref=operator_ref
        )
        return cast(
            JSONObject, await self._c._call(op, idempotency_key=idempotency_key, approval_id=approval_id)
        )

    async def cancel(
        self, creator_id: str, mass_message_id: str, *, idempotency_key: str | None = None
    ) -> JSONObject:
        op = ops.mass_message_cancel(creator_id, mass_message_id)
        return cast(JSONObject, await self._c._call(op, idempotency_key=idempotency_key))


class Automations(_Resource):
    """Message automations and the ice breaker. Saving one DECLARES authorship (``AI_AUTOMATED`` by default,
    or a person's with ``operator_ref=``; a declaration inside ``rule`` is used when no argument is given); a
    price needs action approval (:class:`~evva_partner.ApprovalRequiredError`)."""

    async def list(self, creator_id: str) -> JSONObject:
        return cast(JSONObject, await self._c._call(ops.automations_list(creator_id)))

    async def get(self, creator_id: str, trigger: str) -> JSONObject:
        """One trigger's automation (``getMessageAutomation``)."""
        return cast(JSONObject, await self._c._call(ops.automation_get(creator_id, trigger)))

    async def put(
        self,
        creator_id: str,
        trigger: str,
        rule: Mapping[str, Any],
        *,
        authorship: Authorship | None = None,
        operator_ref: str | None = None,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
    ) -> JSONObject:
        """Create or replace an automation (``upsertMessageAutomation``)."""
        op = ops.automation_put(creator_id, trigger, rule, authorship=authorship, operator_ref=operator_ref)
        return cast(
            JSONObject, await self._c._call(op, idempotency_key=idempotency_key, approval_id=approval_id)
        )

    async def delete(self, creator_id: str, trigger: str) -> None:
        await self._c._call(ops.automation_delete(creator_id, trigger))

    async def history(self, creator_id: str, trigger: str) -> _s.MessageAutomationHistory:
        """The last 50 planned and sent messages of a trigger: ``{rule, sends}`` (one document, no paging)."""
        op = ops.automation_history(creator_id, trigger)
        return cast("_s.MessageAutomationHistory", await self._c._call(op))

    async def get_ice_breaker(self, creator_id: str) -> JSONObject:
        return cast(JSONObject, await self._c._call(ops.ice_breaker_get(creator_id)))

    async def put_ice_breaker(
        self,
        creator_id: str,
        rule: Mapping[str, Any],
        *,
        authorship: Authorship | None = None,
        operator_ref: str | None = None,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
    ) -> JSONObject:
        """Create or replace the ice breaker (``upsertIceBreaker``)."""
        op = ops.ice_breaker_put(creator_id, rule, authorship=authorship, operator_ref=operator_ref)
        return cast(
            JSONObject, await self._c._call(op, idempotency_key=idempotency_key, approval_id=approval_id)
        )


class Leases(_Resource):
    """Conversation coordination: leases and handoff.

    Hold a lease on ONE conversation while an automation answers it and pass its ``fencingToken`` with every
    send: a holder that lost the lease is refused (:class:`~evva_partner.errors.StaleFencingTokenError`)
    instead of interleaving. A person always wins (a takeover or a reply ends the lease — ``lease.lost``), and
    a person's reply pauses automation (:class:`~evva_partner.errors.AutomationPausedError`, 5 min by default)
    — never retried by the SDK. Leases are per conversation: hold as many at once as you serve.
    """

    def __init__(self, client: AsyncEvvaPartnerClient) -> None:
        super().__init__(client)
        self._registry = LeaseRegistry()

    def token_for(self, creator_id: str, conversation_id: str) -> str | None:
        """The current fencing token of the lease this client holds on the conversation (``None``: none held).

        Raises :class:`~evva_partner.errors.LeaseLostError` when the held lease was lost — a send under a
        lease never goes out without its token. Every fenced write (send, paid send, AI fan-reply send, bulk
        items, edit, retract, reaction, pin, unpin — ``contract.LEASE_FENCED_OPERATIONS``) calls this for you,
        including through ``client.operations``.
        """
        return self._registry.token_for(creator_id, conversation_id)

    async def get(self, creator_id: str, conversation_id: str) -> JSONObject:
        """The conversation's coordination state: ``{conversationId, lease, automation, handoff}``."""
        return cast(JSONObject, await self._c._call(ops.lease_get(creator_id, conversation_id)))

    async def acquire(
        self, creator_id: str, conversation_id: str, *, ttl_seconds: int | None = None
    ) -> Lease:
        """Acquire (TTL 15-300 s, default 60). Attempted once; ``LeaseHeldError`` /
        ``AutomationPausedError``."""
        ttl = lease_ttl_seconds(ttl_seconds)
        op = ops.lease(creator_id, conversation_id, action=contract.LEASE_ACTION_ACQUIRE, ttl_seconds=ttl)
        return cast(Lease, await self._c._call(op))

    async def renew(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        fencing_token: str | int,
        ttl_seconds: int | None = None,
    ) -> Lease:
        """Extend under the current token (attempted once; ``hold`` renews again on its own schedule);
        ``StaleFencingTokenError`` once it is
        gone."""
        ttl = lease_ttl_seconds(ttl_seconds)
        op = ops.lease(
            creator_id,
            conversation_id,
            action=contract.LEASE_ACTION_RENEW,
            ttl_seconds=ttl,
            fencing_token=fencing_token,
        )
        return cast(Lease, await self._c._call(op))

    async def release(self, creator_id: str, conversation_id: str, *, fencing_token: str | int) -> Lease:
        """Release (attempted once; a lease also lapses on its own) -> ``{conversationId, released:
        true}``."""
        op = ops.lease(
            creator_id, conversation_id, action=contract.LEASE_ACTION_RELEASE, fencing_token=fencing_token
        )
        return cast(Lease, await self._c._call(op))

    async def handoff(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        reason: str | None = None,
        fencing_token: str | int | None = None,
    ) -> JSONObject:
        """Hand the conversation to a person -> ``{conversationId, status, to, applicationId}``.

        Releases this application's lease (pass its token when you hold one); ``reason`` is a machine code
        (``^[a-z0-9_.:-]{1,64}$``, e.g. ``buyer_requested_human``) — free text is refused.
        """
        op = ops.handoff(creator_id, conversation_id, reason=reason, fencing_token=fencing_token)
        return cast(JSONObject, await self._c._call(op))

    def observe(self, event: Event) -> bool:
        """Route an event to the leases this client holds: a ``lease.lost`` ends the hold it names."""
        return self._registry.observe(event)

    @asynccontextmanager
    async def hold(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        ttl_seconds: int | None = None,
        renew_every: float | None = None,
    ) -> AsyncIterator[HeldLease[asyncio.Event]]:
        """Acquire, renew in a background task at a third of the granted life, release on exit.

        The asyncio twin of :meth:`evva_partner.client.Leases.hold`: ``held.lost`` is an
        :class:`asyncio.Event` (``await held.lost.wait()`` to stop a reply the moment the lease is lost).
        """
        ttl = lease_ttl_seconds(ttl_seconds)
        lease = await self.acquire(creator_id, conversation_id, ttl_seconds=ttl)
        held: HeldLease[asyncio.Event] = HeldLease(creator_id, conversation_id, lease, asyncio.Event(), ttl)
        self._registry.add(held)

        async def renew_loop() -> None:
            while not held.is_lost:
                await asyncio.sleep(held.next_renewal(renew_every))
                try:
                    renewed = await self.renew(
                        creator_id, conversation_id, fencing_token=held.fencing_token, ttl_seconds=ttl
                    )
                except ConflictError as exc:
                    held.lose(LeaseLostError(conversation_id, exc.code or "CONFLICT"))
                except EvvaError:
                    if held.expired():
                        held.lose(LeaseLostError(conversation_id, "EXPIRED"))
                else:
                    held.update(renewed)

        task = asyncio.create_task(renew_loop())
        try:
            yield held
        finally:
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task
            self._registry.remove(held)
            if not held.is_lost:
                with suppress(
                    EvvaError
                ):  # it expires on its own; a failed release only delays the next holder
                    await self.release(creator_id, conversation_id, fencing_token=held.fencing_token)


class Events(_Resource):
    async def list(self, *, after: str | None = None, limit: int | None = None) -> Page[JSONObject]:
        """One page of the durable feed after ``after``. 410 -> ``CursorExpiredError``."""
        return await self._c._page(ops.events_list(after=after, limit=limit), contract.F_ITEMS)

    async def get_checkpoint(
        self,
        consumer: str,
        *,
        partitions: Sequence[int] | None = None,
        fencing_token: str | int | None = None,
    ) -> JSONObject:
        """Acquire, take over or renew a consumer group's lease (``GET /events/checkpoints``).

        Answers ``{consumer, cursor, fencingToken, leaseExpiresAt, partitions}``; ``409 LEASE_HELD`` (with
        ``Retry-After``) while another member holds a requested partition. Pass the ``fencingToken`` back to
        renew.
        """
        return cast(
            JSONObject,
            await self._c._call(
                ops.events_checkpoint_get(
                    consumer=consumer, partitions=partitions, fencing_token=fencing_token
                )
            ),
        )

    async def save_checkpoint(
        self,
        consumer: str,
        cursor: str,
        *,
        fencing_token: str | int,
    ) -> JSONObject:
        """Commit a consumer group's position (``POST /events/checkpoints``) under the lease's token.

        ``409 STALE_FENCING_TOKEN`` / ``NOT_LEASED`` when another member took the lease over.
        """
        return cast(
            JSONObject,
            await self._c._call(
                ops.events_checkpoint(consumer=consumer, cursor=cursor, fencing_token=fencing_token)
            ),
        )


class Bulk(_Resource):
    async def send_messages(
        self, items: Iterable[Mapping[str, Any]], *, idempotency_key: str | None = None
    ) -> JSONObject:
        """Up to 100 sends as one or more creators; see
        :meth:`evva_partner.client.Bulk.send_messages`."""
        return cast(
            JSONObject, await self._c._call(ops.bulk_messages(items), idempotency_key=idempotency_key)
        )


class Sandbox(_Resource):
    """The sandbox world: a SANDBOX application makes a synthetic fan act for one of its agency's sandbox
    creators. Every event a simulation records carries ``data.sandbox: true``; nothing is charged or written.
    The other simulations are ``client.operations.simulate_sandbox_*``.
    """

    async def simulate_interest(
        self,
        creator_id: str,
        signal: str,
        *,
        content_id: str | None = None,
        conversation_id: str | None = None,
        idempotency_key: str | None = None,
    ) -> SandboxSimulation:
        """A synthetic fan shows interest (``simulateSandboxInterest``; scope ``read:buyer_interest``).

        Records the same ``buyer.interest`` event the real act does (``commented`` also ``comment.created``)
        and counts it in the buyer-interest summary. ``content_id`` names one of the creator's posts —
        required for ``content_liked`` / ``content_saved``; ``conversation_id`` names an existing synthetic
        fan (without it a new one acts). Keyed (``idempotency_key`` or a generated one): a retry records
        nothing twice.
        """
        op = ops.sandbox_simulate_interest(
            creator_id, signal=signal, content_id=content_id, conversation_id=conversation_id
        )
        return cast(SandboxSimulation, await self._c._call(op, idempotency_key=idempotency_key))


class Waits(_Resource):
    """Typed polling for the statuses the platform journals no event for (:mod:`~.polling`).

    Full-jitter backoff (1 s doubling to ``max_delay``), at most ``max_wait`` seconds in all
    (:class:`~evva_partner.polling.PollTimeoutError` carries the last answer), a 429/503 waits its
    ``Retry-After``. Each returns the terminal answer; a FAILED / REFUSED outcome is an answer, not an error.
    """

    async def media_processing(
        self,
        creator_id: str,
        media_asset_ids: str | Sequence[str],
        *,
        max_wait: float = polling.DEFAULT_MAX_WAIT,
        initial_delay: float = polling.DEFAULT_INITIAL_DELAY,
        max_delay: float = polling.DEFAULT_MAX_DELAY,
    ) -> _s.MediaAssetStatuses:
        """Until every asset is ``ready`` / ``failed`` / ``unavailable`` (``getMediaAssetStatuses``)."""
        ids, query = polling.media_ids_param(media_asset_ids)

        async def fetch() -> _s.MediaAssetStatuses:
            return await self._c.operations.get_media_asset_statuses(creator_id, ids=query)

        return await polling.async_wait_for(
            fetch,
            until=lambda answer: polling.media_settled(answer, ids),
            max_wait=max_wait,
            initial_delay=initial_delay,
            max_delay=max_delay,
            sleep=self._c._sleep,
        )

    async def ai_studio_image(
        self,
        creator_id: str,
        generation_ref: str,
        *,
        max_wait: float = polling.DEFAULT_MAX_WAIT,
        initial_delay: float = polling.DEFAULT_INITIAL_DELAY,
        max_delay: float = polling.DEFAULT_MAX_DELAY,
    ) -> _s.AiGenerationEnvelope:
        """Until the Studio generation is terminal (``getAiStudioImage``; read ``generation.state``)."""

        async def fetch() -> _s.AiGenerationEnvelope:
            return await self._c.operations.get_ai_studio_image(creator_id, generation_ref)

        return await polling.async_wait_for(
            fetch,
            until=polling.ai_image_settled,
            max_wait=max_wait,
            initial_delay=initial_delay,
            max_delay=max_delay,
            sleep=self._c._sleep,
        )

    async def ai_workflow_run(
        self,
        creator_id: str,
        run_ref: str,
        *,
        max_wait: float = polling.DEFAULT_MAX_WAIT,
        initial_delay: float = polling.DEFAULT_INITIAL_DELAY,
        max_delay: float = polling.DEFAULT_MAX_DELAY,
    ) -> _s.AiWorkflowRunEnvelope:
        """Until the workflow run is terminal (``getAiWorkflowRun``, which also advances it)."""

        async def fetch() -> _s.AiWorkflowRunEnvelope:
            return await self._c.operations.get_ai_workflow_run(creator_id, run_ref)

        return await polling.async_wait_for(
            fetch,
            until=polling.ai_workflow_run_settled,
            max_wait=max_wait,
            initial_delay=initial_delay,
            max_delay=max_delay,
            sleep=self._c._sleep,
        )

    async def ai_automation_run(
        self,
        creator_id: str,
        run_ref: str,
        *,
        max_wait: float = polling.DEFAULT_MAX_WAIT,
        initial_delay: float = polling.DEFAULT_INITIAL_DELAY,
        max_delay: float = polling.DEFAULT_MAX_DELAY,
    ) -> _s.AiOpaqueObject:
        """Until the automation run is terminal (``getAiAutomationRun``; ``run.state``)."""

        async def fetch() -> _s.AiOpaqueObject:
            return await self._c.operations.get_ai_automation_run(creator_id, run_ref)

        return await polling.async_wait_for(
            fetch,
            until=polling.ai_automation_run_settled,
            max_wait=max_wait,
            initial_delay=initial_delay,
            max_delay=max_delay,
            sleep=self._c._sleep,
        )

    async def scheduled_content(
        self,
        creator_id: str,
        content_id: str,
        *,
        max_wait: float = polling.DEFAULT_MAX_WAIT,
        initial_delay: float = polling.DEFAULT_INITIAL_DELAY,
        max_delay: float = polling.DEFAULT_MAX_DELAY,
    ) -> _s.ContentItemEnvelope:
        """Until the scheduled post left its draft (``getContent``; see ``polling.content_settled``)."""

        async def fetch() -> _s.ContentItemEnvelope:
            return await self._c.operations.get_content(creator_id, content_id)

        return await polling.async_wait_for(
            fetch,
            until=polling.content_settled,
            max_wait=max_wait,
            initial_delay=initial_delay,
            max_delay=max_delay,
            sleep=self._c._sleep,
        )
