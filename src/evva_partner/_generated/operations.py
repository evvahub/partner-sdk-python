# Generated from the OpenAPI document of the EVVA Partner API. Do not edit.
"""One typed method per operation an application may call.

Generated from the Partner API OpenAPI document 1.5.0 and AsyncAPI document 1.6.0.

``client.operations.<snake_case(operationId)>(...)`` — path parameters positional, then the JSON
body (``body=``, a ``schemas`` TypedDict), query parameters keyword-only. Every call goes through
the client's transport: authentication, ``X-Request-Id``, an ``Idempotency-Key`` on every
operation whose spec declares one (``idempotency_key=`` to reuse yours; the others are attempted
once), retries of safe/keyed calls only, typed errors,
and ``202 APPROVAL_REQUIRED`` raised as ``ApprovalRequiredError`` (re-send with ``approval_id=``).
Every paged list (cursor or offset paging, see ``generate_contract.Paging``) also has
``iter_<name>`` walking every page. ``headers=`` adds request headers to one call
(``X-Creator-Id``); the headers the SDK sends itself (``_opspec.RESERVED_HEADERS``) cannot be
set that way.
"""

from __future__ import annotations

import typing as _t

from .. import schemas as _s
from .._opspec import AsyncTransport, CallOptions, Headers, Timeout, Transport
from ..pagination import (
    AsyncOffsetPaginator,
    AsyncPaginator,
    OffsetPaginator,
    Page,
    Paginator,
    parse_page,
)


class Operations:
    """Every application operation, synchronous (260; see the module docstring)."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    # ── Application ────────────────────────────────────────────────────────────────────────────────────────

    def get_application_capabilities(
        self,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.Capabilities:
        """Get capabilities — ``GET /partner/v1/app/capabilities``."""
        return _t.cast(
            "_s.Capabilities",
            self._transport.call(
                "getApplicationCapabilities",
                {},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_application_me(
        self,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ApplicationMe:
        """Get the calling application — ``GET /partner/v1/app/me``."""
        return _t.cast(
            "_s.ApplicationMe",
            self._transport.call(
                "getApplicationMe",
                {},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Accounts ───────────────────────────────────────────────────────────────────────────────────────────

    def list_accounts(
        self,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ListAccountsResponse:
        """List creator accounts — ``GET /partner/v1/accounts``."""
        return _t.cast(
            "_s.ListAccountsResponse",
            self._transport.call(
                "listAccounts",
                {},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Sandbox ────────────────────────────────────────────────────────────────────────────────────────────

    def simulate_sandbox_interest(
        self,
        creator_id: str,
        body: _s.SandboxSimulateRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SandboxSimulation:
        """Simulate buyer interest — ``POST /partner/v1/sandbox/creators/{creatorId}/simulate/interest``;
        scopes ``read:buyer_interest``.
        """
        return _t.cast(
            "_s.SandboxSimulation",
            self._transport.call(
                "simulateSandboxInterest",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def simulate_sandbox_message(
        self,
        creator_id: str,
        *,
        body: _s.SandboxSimulateRequest | None = None,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SandboxSimulation:
        """Simulate a fan message — ``POST /partner/v1/sandbox/creators/{creatorId}/simulate/message``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.SandboxSimulation",
            self._transport.call(
                "simulateSandboxMessage",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def simulate_sandbox_order(
        self,
        creator_id: str,
        *,
        body: _s.SandboxSimulateRequest | None = None,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SandboxSimulation:
        """Simulate a custom-request order — ``POST /partner/v1/sandbox/creators/{creatorId}/simulate/order``;
        scopes ``read:orders``.
        """
        return _t.cast(
            "_s.SandboxSimulation",
            self._transport.call(
                "simulateSandboxOrder",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def simulate_sandbox_ppv_unlock(
        self,
        creator_id: str,
        *,
        body: _s.SandboxSimulateRequest | None = None,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SandboxSimulation:
        """Simulate a pay-per-view unlock — ``POST
        /partner/v1/sandbox/creators/{creatorId}/simulate/ppv-unlock``; scopes ``read:messages``.
        """
        return _t.cast(
            "_s.SandboxSimulation",
            self._transport.call(
                "simulateSandboxPpvUnlock",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def simulate_sandbox_subscription(
        self,
        creator_id: str,
        *,
        body: _s.SandboxSimulateRequest | None = None,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SandboxSimulation:
        """Simulate a subscription — ``POST /partner/v1/sandbox/creators/{creatorId}/simulate/subscription``;
        scopes ``read:subscribers``.
        """
        return _t.cast(
            "_s.SandboxSimulation",
            self._transport.call(
                "simulateSandboxSubscription",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def simulate_sandbox_tip(
        self,
        creator_id: str,
        *,
        body: _s.SandboxSimulateRequest | None = None,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SandboxSimulation:
        """Simulate a tip — ``POST /partner/v1/sandbox/creators/{creatorId}/simulate/tip``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.SandboxSimulation",
            self._transport.call(
                "simulateSandboxTip",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    # ── Events ─────────────────────────────────────────────────────────────────────────────────────────────

    def list_events(
        self,
        *,
        after: str | None = None,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.EventPage:
        """List events — ``GET /partner/v1/events``."""
        return _t.cast(
            "_s.EventPage",
            self._transport.call(
                "listEvents",
                {},
                {"after": after, "limit": limit},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_events(
        self,
        *,
        limit: int | None = None,
        after: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.IntegrationEvent]:
        """Every ``items`` item of ``list_events``, page after page (follows ``nextCursor`` into ``after``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_events(
                    limit=limit,
                    after=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, after)

    def get_event_checkpoint(
        self,
        *,
        consumer: str,
        partitions: str | None = None,
        fencing_token: _s.FencingToken | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.EventCheckpointLease:
        """Acquire or renew a consumer lease — ``GET /partner/v1/events/checkpoints``."""
        return _t.cast(
            "_s.EventCheckpointLease",
            self._transport.call(
                "getEventCheckpoint",
                {},
                {"consumer": consumer, "partitions": partitions, "fencingToken": fencing_token},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def commit_event_checkpoint(
        self,
        body: _s.EventCheckpointCommitRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.EventCheckpointCommitted:
        """Commit a consumer group checkpoint — ``POST /partner/v1/events/checkpoints``; no Idempotency-Key in
        the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.EventCheckpointCommitted",
            self._transport.call(
                "commitEventCheckpoint",
                {},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Messaging ──────────────────────────────────────────────────────────────────────────────────────────

    def list_conversations(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        view: _t.Literal["chat"] | None = None,
        fields: _t.Literal["counters"] | None = None,
        archived: _t.Literal["exclude", "only", "all"] | None = None,
        sort: _t.Literal["recent", "spend", "unanswered"] | None = None,
        q: str | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationInboxPage | _s.ChatConversationPage:
        """List conversations — ``GET /partner/v1/accounts/{creatorId}/conversations``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.ConversationInboxPage | _s.ChatConversationPage",
            self._transport.call(
                "listConversations",
                {"creator_id": creator_id},
                {
                    "skip": skip,
                    "take": take,
                    "view": view,
                    "fields": fields,
                    "archived": archived,
                    "sort": sort,
                    "q": q,
                    "cursor": cursor,
                },
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_conversations(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        view: _t.Literal["chat"] | None = None,
        fields: _t.Literal["counters"] | None = None,
        archived: _t.Literal["exclude", "only", "all"] | None = None,
        sort: _t.Literal["recent", "spend", "unanswered"] | None = None,
        q: str | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.ConversationInboxRow | _s.ChatConversationRow]:
        """Every ``items`` item of ``list_conversations``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_conversations(
                    creator_id,
                    skip=skip,
                    take=take,
                    view=view,
                    fields=fields,
                    archived=archived,
                    sort=sort,
                    q=q,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, cursor)

    def get_buyer_context(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BuyerContext:
        """Get the buyer context — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/context``; scopes
        ``read:buyer_context``.
        """
        return _t.cast(
            "_s.BuyerContext",
            self._transport.call(
                "getBuyerContext",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_messages(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        take: int | None = None,
        before: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessagePage:
        """List messages — ``GET /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages``;
        scopes ``read:messages``.
        """
        return _t.cast(
            "_s.MessagePage",
            self._transport.call(
                "listMessages",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                {"take": take, "before": before},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_messages(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        take: int | None = None,
        before: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.DirectMessage]:
        """Every ``messages`` item of ``list_messages``, page after page (follows ``nextCursor`` into
        ``before``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_messages(
                    creator_id,
                    conversation_id,
                    take=take,
                    before=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "messages",
                "nextCursor",
            )

        return Paginator(fetch, before)

    def send_message(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.SendMessageRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageEnvelope:
        """Send a message — ``POST /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages``;
        scopes ``write:messages``; needs action approval when it sets ``viewOnce``, ``expiresAt``: may
        raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MessageEnvelope",
            self._transport.call(
                "sendMessage",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_conversation_presence(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.PresenceResult:
        """Get the fan's presence — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/presence``; scopes
        ``read:messages``, ``read:presence``.
        """
        return _t.cast(
            "_s.PresenceResult",
            self._transport.call(
                "getConversationPresence",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def mark_conversation_read(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarkReadResult:
        """Mark a conversation read — ``POST
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/read``; scopes ``write:messages``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MarkReadResult",
            self._transport.call(
                "markConversationRead",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Chat ───────────────────────────────────────────────────────────────────────────────────────────────

    def archive_conversation(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Archive a conversation — ``PUT
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/archive``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "archiveConversation",
            {"creator_id": creator_id, "conversation_id": conversation_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def unarchive_conversation(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Restore an archived conversation — ``DELETE
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/archive``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "unarchiveConversation",
            {"creator_id": creator_id, "conversation_id": conversation_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def get_conversation_block(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BlockState:
        """Get a conversation's block state — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/block``; scopes ``read:messages``.
        """
        return _t.cast(
            "_s.BlockState",
            self._transport.call(
                "getConversationBlock",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def block_conversation_counterpart(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BlockChange:
        """Block a conversation's fan — ``PUT
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/block``; scopes ``write:blocks``;
        needs action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.BlockChange",
            self._transport.call(
                "blockConversationCounterpart",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def unblock_conversation_counterpart(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BlockChange:
        """Unblock a conversation's fan — ``DELETE
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/block``; scopes ``write:blocks``;
        needs action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.BlockChange",
            self._transport.call(
                "unblockConversationCounterpart",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def list_conversation_links(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        before: str | None = None,
        take: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationLinksPage:
        """List a conversation's links — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/links``; scopes ``read:messages``.
        """
        return _t.cast(
            "_s.ConversationLinksPage",
            self._transport.call(
                "listConversationLinks",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                {"before": before, "take": take},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_conversation_links(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        take: int | None = None,
        before: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.ConversationLinksPageItemsItem]:
        """Every ``items`` item of ``list_conversation_links``, page after page (follows ``nextCursor`` into
        ``before``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_conversation_links(
                    creator_id,
                    conversation_id,
                    take=take,
                    before=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, before)

    def list_conversation_media(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        before: str | None = None,
        take: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationMediaPage:
        """List a conversation's media — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/media``; scopes ``read:messages``.
        """
        return _t.cast(
            "_s.ConversationMediaPage",
            self._transport.call(
                "listConversationMedia",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                {"before": before, "take": take},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_conversation_media(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        take: int | None = None,
        before: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.ConversationMediaPageItemsItem]:
        """Every ``items`` item of ``list_conversation_media``, page after page (follows ``nextCursor`` into
        ``before``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_conversation_media(
                    creator_id,
                    conversation_id,
                    take=take,
                    before=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, before)

    def edit_message(
        self,
        creator_id: str,
        conversation_id: str,
        message_id: str,
        body: _s.EditMessageRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.EditMessageResponse:
        """Edit a message — ``PATCH
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/{messageId}``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.EditMessageResponse",
            self._transport.call(
                "editMessage",
                {"creator_id": creator_id, "conversation_id": conversation_id, "message_id": message_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def retract_message(
        self,
        creator_id: str,
        conversation_id: str,
        message_id: str,
        *,
        fencing_token: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Withdraw a message — ``DELETE
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/{messageId}``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "retractMessage",
            {"creator_id": creator_id, "conversation_id": conversation_id, "message_id": message_id},
            {"fencingToken": fencing_token},
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def toggle_message_reaction(
        self,
        creator_id: str,
        conversation_id: str,
        message_id: str,
        body: _s.ToggleMessageReactionRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ToggleMessageReactionResponse:
        """Toggle a reaction — ``POST
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/{messageId}/reactions``;
        scopes ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ToggleMessageReactionResponse",
            self._transport.call(
                "toggleMessageReaction",
                {"creator_id": creator_id, "conversation_id": conversation_id, "message_id": message_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def report_message(
        self,
        creator_id: str,
        conversation_id: str,
        message_id: str,
        body: _s.ReportMessageRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ReportMessageResponse:
        """Report a message — ``POST
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/{messageId}/report``;
        scopes ``write:reports``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.ReportMessageResponse",
            self._transport.call(
                "reportMessage",
                {"creator_id": creator_id, "conversation_id": conversation_id, "message_id": message_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_message_status(
        self,
        creator_id: str,
        conversation_id: str,
        message_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageStatus:
        """Get a message's status — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/{messageId}/status``;
        scopes ``read:messages``.
        """
        return _t.cast(
            "_s.MessageStatus",
            self._transport.call(
                "getMessageStatus",
                {"creator_id": creator_id, "conversation_id": conversation_id, "message_id": message_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_messages_after(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        cursor: str,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageForwardPage:
        """List newer messages — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/after``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.MessageForwardPage",
            self._transport.call(
                "listMessagesAfter",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                {"cursor": cursor, "limit": limit},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_messages_after(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        cursor: str,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.DirectMessage]:
        """Every ``messages`` item of ``list_messages_after``, page after page (follows ``newer`` into
        ``cursor``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_messages_after(
                    creator_id,
                    conversation_id,
                    limit=limit,
                    cursor=page_cursor or cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "messages",
                "newer",
            )

        return Paginator(fetch, cursor)

    def search_conversation_messages(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        q: str,
        before: str | None = None,
        take: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageSearchPage:
        """Search a conversation's messages — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/search``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.MessageSearchPage",
            self._transport.call(
                "searchConversationMessages",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                {"q": q, "before": before, "take": take},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_search_conversation_messages(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        q: str,
        take: int | None = None,
        before: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.MessageSearchPageItemsItem]:
        """Every ``items`` item of ``search_conversation_messages``, page after page (follows ``nextCursor``
        into ``before``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.search_conversation_messages(
                    creator_id,
                    conversation_id,
                    q=q,
                    take=take,
                    before=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, before)

    def get_message_window(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        anchor: str,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageWindow:
        """Get messages around a message — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/window``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.MessageWindow",
            self._transport.call(
                "getMessageWindow",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                {"anchor": anchor, "limit": limit},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def mute_conversation_fan(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanLabel:
        """Mute a conversation's fan — ``PUT
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/mute``; scopes ``write:messages``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanLabel",
            self._transport.call(
                "muteConversationFan",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def unmute_conversation_fan(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanLabel:
        """Unmute a conversation's fan — ``DELETE
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/mute``; scopes ``write:messages``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanLabel",
            self._transport.call(
                "unmuteConversationFan",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def set_conversation_nickname(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.SetConversationNicknameRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanLabel:
        """Set a fan's nickname — ``PUT
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/nickname``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanLabel",
            self._transport.call(
                "setConversationNickname",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def pin_message(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.PinMessageRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Pin a message — ``PUT /partner/v1/accounts/{creatorId}/conversations/{conversationId}/pin``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "pinMessage",
            {"creator_id": creator_id, "conversation_id": conversation_id},
            None,
            body,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def unpin_message(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        fencing_token: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Unpin a message — ``DELETE /partner/v1/accounts/{creatorId}/conversations/{conversationId}/pin``;
        scopes ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "unpinMessage",
            {"creator_id": creator_id, "conversation_id": conversation_id},
            {"fencingToken": fencing_token},
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def snooze_conversation(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.SnoozeConversationRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationFanFacets:
        """Snooze a conversation — ``PUT
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/snooze``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ConversationFanFacets",
            self._transport.call(
                "snoozeConversation",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def unsnooze_conversation(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationFanFacets:
        """Cancel a conversation's snooze — ``DELETE
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/snooze``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ConversationFanFacets",
            self._transport.call(
                "unsnoozeConversation",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def set_conversation_triage_mark(
        self,
        creator_id: str,
        conversation_id: str,
        mark: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationFanFacets:
        """Set a triage mark — ``PUT
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/triage/{mark}``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ConversationFanFacets",
            self._transport.call(
                "setConversationTriageMark",
                {"creator_id": creator_id, "conversation_id": conversation_id, "mark": mark},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def clear_conversation_triage_mark(
        self,
        creator_id: str,
        conversation_id: str,
        mark: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationFanFacets:
        """Remove a triage mark — ``DELETE
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/triage/{mark}``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ConversationFanFacets",
            self._transport.call(
                "clearConversationTriageMark",
                {"creator_id": creator_id, "conversation_id": conversation_id, "mark": mark},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_pinned_conversations(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ListPinnedConversationsResponse:
        """List pinned conversations — ``GET /partner/v1/accounts/{creatorId}/conversations/pinned``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.ListPinnedConversationsResponse",
            self._transport.call(
                "listPinnedConversations",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_conversation_presence(
        self,
        creator_id: str,
        *,
        conversation_ids: str,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ListConversationPresenceResponse:
        """Get fan presence — ``GET /partner/v1/accounts/{creatorId}/conversations/presence``; scopes
        ``read:messages``, ``read:presence``.
        """
        return _t.cast(
            "_s.ListConversationPresenceResponse",
            self._transport.call(
                "listConversationPresence",
                {"creator_id": creator_id},
                {"conversationIds": conversation_ids},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_conversation_triage(
        self,
        creator_id: str,
        *,
        ids: str,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.GetConversationTriageResponse:
        """List triage marks — ``GET /partner/v1/accounts/{creatorId}/conversations/triage``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.GetConversationTriageResponse",
            self._transport.call(
                "getConversationTriage",
                {"creator_id": creator_id},
                {"ids": ids},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_unread_count(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.GetUnreadCountResponse:
        """Get the unread count — ``GET /partner/v1/accounts/{creatorId}/conversations/unread``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.GetUnreadCountResponse",
            self._transport.call(
                "getUnreadCount",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_fan_block(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BlockState:
        """Get a fan's block state — ``GET /partner/v1/accounts/{creatorId}/fans/{fanRef}/block``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.BlockState",
            self._transport.call(
                "getFanBlock",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def block_fan(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BlockChange:
        """Block a fan — ``PUT /partner/v1/accounts/{creatorId}/fans/{fanRef}/block``; scopes
        ``write:blocks``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.BlockChange",
            self._transport.call(
                "blockFan",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def unblock_fan(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BlockChange:
        """Unblock a fan — ``DELETE /partner/v1/accounts/{creatorId}/fans/{fanRef}/block``; scopes
        ``write:blocks``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.BlockChange",
            self._transport.call(
                "unblockFan",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def open_fan_conversation(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.OpenFanConversationResponse:
        """Open a conversation with a fan — ``POST
        /partner/v1/accounts/{creatorId}/fans/{fanRef}/conversation``; scopes ``write:messages``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.OpenFanConversationResponse",
            self._transport.call(
                "openFanConversation",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def import_provider_asset(
        self,
        creator_id: str,
        body: _s.ImportProviderAssetRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ProviderAssetImport:
        """Import a GIF or sticker — ``POST /partner/v1/accounts/{creatorId}/media/provider-assets/imports``;
        scopes ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ProviderAssetImport",
            self._transport.call(
                "importProviderAsset",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def search_provider_assets(
        self,
        creator_id: str,
        *,
        provider: str,
        q: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ProviderAssetSearchPage:
        """Search GIFs or stickers — ``GET /partner/v1/accounts/{creatorId}/media/provider-assets/search``;
        scopes ``write:messages``.
        """
        return _t.cast(
            "_s.ProviderAssetSearchPage",
            self._transport.call(
                "searchProviderAssets",
                {"creator_id": creator_id},
                {"provider": provider, "q": q, "cursor": cursor, "limit": limit},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_search_provider_assets(
        self,
        creator_id: str,
        *,
        provider: str,
        q: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.ProviderAssetSearchPageResultsItem]:
        """Every ``results`` item of ``search_provider_assets``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.search_provider_assets(
                    creator_id,
                    provider=provider,
                    q=q,
                    limit=limit,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "results",
                "nextCursor",
            )

        return Paginator(fetch, cursor)

    def list_message_templates(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ListMessageTemplatesResponse:
        """List saved replies — ``GET /partner/v1/accounts/{creatorId}/message-templates``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.ListMessageTemplatesResponse",
            self._transport.call(
                "listMessageTemplates",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def create_message_template(
        self,
        creator_id: str,
        body: _s.MessageTemplateWrite,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageTemplateEnvelope:
        """Create a saved reply — ``POST /partner/v1/accounts/{creatorId}/message-templates``; scopes
        ``write:messages``; needs action approval when it sets ``unlockPrice``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MessageTemplateEnvelope",
            self._transport.call(
                "createMessageTemplate",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def update_message_template(
        self,
        creator_id: str,
        template_ref: str,
        body: _s.MessageTemplateWrite,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageTemplateEnvelope:
        """Replace a saved reply — ``PUT /partner/v1/accounts/{creatorId}/message-templates/{templateRef}``;
        scopes ``write:messages``; needs action approval when it sets ``unlockPrice``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MessageTemplateEnvelope",
            self._transport.call(
                "updateMessageTemplate",
                {"creator_id": creator_id, "template_ref": template_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def delete_message_template(
        self,
        creator_id: str,
        template_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Delete a saved reply — ``DELETE /partner/v1/accounts/{creatorId}/message-templates/{templateRef}``;
        scopes ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "deleteMessageTemplate",
            {"creator_id": creator_id, "template_ref": template_ref},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    # ── Paid messages ──────────────────────────────────────────────────────────────────────────────────────

    def send_paid_message(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.SendPaidMessageRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.PaidMessageSendResult:
        """Send a pay-per-view message — ``POST
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/paid-messages``; scopes
        ``write:paid_messages``, ``write:messages``; needs action approval: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.PaidMessageSendResult",
            self._transport.call(
                "sendPaidMessage",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def quote_paid_message(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.PaidMessageQuoteRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.PaidMessageQuoteEnvelope:
        """Quote a price in a conversation — ``POST
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/paid-messages/quote``; scopes
        ``write:paid_messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.PaidMessageQuoteEnvelope",
            self._transport.call(
                "quotePaidMessage",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def quote_creator_paid_price(
        self,
        creator_id: str,
        body: _s.PaidMessageQuoteRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.PaidMessageQuoteEnvelope:
        """Quote a price without a conversation — ``POST
        /partner/v1/accounts/{creatorId}/paid-messages/quote``; scopes ``write:paid_messages``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.PaidMessageQuoteEnvelope",
            self._transport.call(
                "quoteCreatorPaidPrice",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Bulk ───────────────────────────────────────────────────────────────────────────────────────────────

    def bulk_send_messages(
        self,
        body: _s.BulkMessagesRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BulkMessagesResult:
        """Send messages in bulk — ``POST /partner/v1/bulk/messages``; scopes ``write:messages``."""
        return _t.cast(
            "_s.BulkMessagesResult",
            self._transport.call(
                "bulkSendMessages",
                {},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    # ── Conversation leases ────────────────────────────────────────────────────────────────────────────────

    def handoff_conversation(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.HandoffRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.HandoffResult:
        """Request a handoff to a person — ``POST
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/handoff``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.HandoffResult",
            self._transport.call(
                "handoffConversation",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_conversation_lease(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationCoordination:
        """Get the coordination state — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/lease``; scopes ``read:messages``.
        """
        return _t.cast(
            "_s.ConversationCoordination",
            self._transport.call(
                "getConversationLease",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def manage_conversation_lease(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.LeaseRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationLease | _s.ConversationLeaseReleased:
        """Acquire or release a lease — ``POST
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/lease``; scopes ``write:messages``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ConversationLease | _s.ConversationLeaseReleased",
            self._transport.call(
                "manageConversationLease",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Mass messages ──────────────────────────────────────────────────────────────────────────────────────

    def get_mass_message_insights(
        self,
        creator_id: str,
        *,
        range: _t.Literal["7d", "30d", "90d", "all"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessageInsights:
        """Get mass message insights — ``GET /partner/v1/accounts/{creatorId}/mass-message-insights``; scopes
        ``read:mass_messages``.
        """
        return _t.cast(
            "_s.MassMessageInsights",
            self._transport.call(
                "getMassMessageInsights",
                {"creator_id": creator_id},
                {"range": range},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_mass_messages(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessagePage:
        """List mass messages — ``GET /partner/v1/accounts/{creatorId}/mass-messages``; scopes
        ``read:mass_messages``.
        """
        return _t.cast(
            "_s.MassMessagePage",
            self._transport.call(
                "listMassMessages",
                {"creator_id": creator_id},
                {"skip": skip, "take": take},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_mass_messages(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        skip: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> OffsetPaginator[_s.MassMessage]:
        """Every ``items`` item of ``list_mass_messages``, page after page (``skip`` advances by the items
        received).
        """
        def fetch(page_skip: int | None) -> Page[_t.Any]:
            return parse_page(
                self.list_mass_messages(
                    creator_id,
                    take=take,
                    skip=page_skip,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
            )

        return OffsetPaginator(fetch, skip, take)

    def create_mass_message(
        self,
        creator_id: str,
        body: _s.CreateMassMessageRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessageWriteEnvelope:
        """Create a mass message draft — ``POST /partner/v1/accounts/{creatorId}/mass-messages``; scopes
        ``write:mass_messages``; needs action approval when it sets ``price``, ``unlockPrice``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MassMessageWriteEnvelope",
            self._transport.call(
                "createMassMessage",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_mass_message(
        self,
        creator_id: str,
        mid: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessageEnvelope:
        """Get a mass message — ``GET /partner/v1/accounts/{creatorId}/mass-messages/{mid}``; scopes
        ``read:mass_messages``.
        """
        return _t.cast(
            "_s.MassMessageEnvelope",
            self._transport.call(
                "getMassMessage",
                {"creator_id": creator_id, "mid": mid},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def update_mass_message(
        self,
        creator_id: str,
        mid: str,
        body: _s.UpdateMassMessageRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessageWriteEnvelope:
        """Replace an unsent mass message — ``PATCH /partner/v1/accounts/{creatorId}/mass-messages/{mid}``;
        scopes ``write:mass_messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MassMessageWriteEnvelope",
            self._transport.call(
                "updateMassMessage",
                {"creator_id": creator_id, "mid": mid},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def cancel_mass_message(
        self,
        creator_id: str,
        mid: str,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessageEnvelope:
        """Cancel a mass message — ``POST /partner/v1/accounts/{creatorId}/mass-messages/{mid}/cancel``;
        scopes ``write:mass_messages``.
        """
        return _t.cast(
            "_s.MassMessageEnvelope",
            self._transport.call(
                "cancelMassMessage",
                {"creator_id": creator_id, "mid": mid},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_mass_message_opens(
        self,
        creator_id: str,
        mid: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessageOpens:
        """Get mass message opens — ``GET /partner/v1/accounts/{creatorId}/mass-messages/{mid}/opens``; scopes
        ``read:mass_messages``.
        """
        return _t.cast(
            "_s.MassMessageOpens",
            self._transport.call(
                "getMassMessageOpens",
                {"creator_id": creator_id, "mid": mid},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def queue_mass_message(
        self,
        creator_id: str,
        mid: str,
        *,
        body: _s.QueueMassMessageRequest | None = None,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessageEnvelope:
        """Queue a mass message — ``POST /partner/v1/accounts/{creatorId}/mass-messages/{mid}/queue``; scopes
        ``write:mass_messages``; needs action approval when it sets ``unlockPrice``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MassMessageEnvelope",
            self._transport.call(
                "queueMassMessage",
                {"creator_id": creator_id, "mid": mid},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    # ── Automations ────────────────────────────────────────────────────────────────────────────────────────

    def get_ice_breaker(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.IceBreakerEnvelope:
        """Get the welcome message — ``GET /partner/v1/accounts/{creatorId}/ice-breaker``; scopes
        ``read:ice_breaker``.
        """
        return _t.cast(
            "_s.IceBreakerEnvelope",
            self._transport.call(
                "getIceBreaker",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def upsert_ice_breaker(
        self,
        creator_id: str,
        body: _s.UpsertIceBreakerRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.IceBreakerEnvelope:
        """Set the welcome message — ``PUT /partner/v1/accounts/{creatorId}/ice-breaker``; scopes
        ``write:ice_breaker``; needs action approval when it sets ``unlockPrice``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.IceBreakerEnvelope",
            self._transport.call(
                "upsertIceBreaker",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def delete_ice_breaker(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Delete the welcome message — ``DELETE /partner/v1/accounts/{creatorId}/ice-breaker``; scopes
        ``write:ice_breaker``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "deleteIceBreaker",
            {"creator_id": creator_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def list_message_automations(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageAutomationList:
        """List message automations — ``GET /partner/v1/accounts/{creatorId}/message-automations``; scopes
        ``read:automations``.
        """
        return _t.cast(
            "_s.MessageAutomationList",
            self._transport.call(
                "listMessageAutomations",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_message_automation(
        self,
        creator_id: str,
        trigger: _s.MessageAutomationTrigger,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.GetMessageAutomationResponse:
        """Get a message automation — ``GET /partner/v1/accounts/{creatorId}/message-automations/{trigger}``;
        scopes ``read:automations``.
        """
        return _t.cast(
            "_s.GetMessageAutomationResponse",
            self._transport.call(
                "getMessageAutomation",
                {"creator_id": creator_id, "trigger": trigger},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def upsert_message_automation(
        self,
        creator_id: str,
        trigger: _s.MessageAutomationTrigger,
        body: _s.UpsertMessageAutomationRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.UpsertMessageAutomationResponse:
        """Set a message automation — ``PUT /partner/v1/accounts/{creatorId}/message-automations/{trigger}``;
        scopes ``write:automations``; needs action approval when it sets ``unlockPrice``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.UpsertMessageAutomationResponse",
            self._transport.call(
                "upsertMessageAutomation",
                {"creator_id": creator_id, "trigger": trigger},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def delete_message_automation(
        self,
        creator_id: str,
        trigger: _s.MessageAutomationTrigger,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.DeleteMessageAutomationResponse | None:
        """Delete a message automation — ``DELETE
        /partner/v1/accounts/{creatorId}/message-automations/{trigger}``; scopes ``write:automations``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.DeleteMessageAutomationResponse | None",
            self._transport.call(
                "deleteMessageAutomation",
                {"creator_id": creator_id, "trigger": trigger},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_message_automation_history(
        self,
        creator_id: str,
        trigger: _s.MessageAutomationTrigger,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageAutomationHistory:
        """List automation send history — ``GET
        /partner/v1/accounts/{creatorId}/message-automations/{trigger}/history``; scopes
        ``read:automations``.
        """
        return _t.cast(
            "_s.MessageAutomationHistory",
            self._transport.call(
                "listMessageAutomationHistory",
                {"creator_id": creator_id, "trigger": trigger},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Fans ───────────────────────────────────────────────────────────────────────────────────────────────

    def list_buyer_interest(
        self,
        creator_id: str,
        *,
        since: str | None = None,
        signal: _s.BuyerInterestSignal | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BuyerInterestPage:
        """List buyer interest — ``GET /partner/v1/accounts/{creatorId}/buyer-interest``; scopes
        ``read:buyer_interest``.
        """
        return _t.cast(
            "_s.BuyerInterestPage",
            self._transport.call(
                "listBuyerInterest",
                {"creator_id": creator_id},
                {"since": since, "signal": signal, "cursor": cursor, "limit": limit},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_buyer_interest(
        self,
        creator_id: str,
        *,
        since: str | None = None,
        signal: _s.BuyerInterestSignal | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.BuyerInterestSummary]:
        """Every ``items`` item of ``list_buyer_interest``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_buyer_interest(
                    creator_id,
                    since=since,
                    signal=signal,
                    limit=limit,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, cursor)

    def open_buyer_conversation(
        self,
        creator_id: str,
        buyer_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BuyerConversationOpened:
        """Open a conversation with a buyer — ``POST
        /partner/v1/accounts/{creatorId}/buyers/{buyerRef}/conversation``; scopes ``read:buyer_interest``,
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.BuyerConversationOpened",
            self._transport.call(
                "openBuyerConversation",
                {"creator_id": creator_id, "buyer_ref": buyer_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_buyer_interest(
        self,
        creator_id: str,
        buyer_ref: str,
        *,
        since: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BuyerInterestDetail:
        """Get a buyer's interest — ``GET /partner/v1/accounts/{creatorId}/buyers/{buyerRef}/interest``;
        scopes ``read:buyer_interest``.
        """
        return _t.cast(
            "_s.BuyerInterestDetail",
            self._transport.call(
                "getBuyerInterest",
                {"creator_id": creator_id, "buyer_ref": buyer_ref},
                {"since": since},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_conversation_spend(
        self,
        creator_id: str,
        *,
        ids: str,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ListConversationSpendResponse:
        """List fan spend by conversation — ``GET /partner/v1/accounts/{creatorId}/conversations/spend``;
        scopes ``read:subscribers:spend``.
        """
        return _t.cast(
            "_s.ListConversationSpendResponse",
            self._transport.call(
                "listConversationSpend",
                {"creator_id": creator_id},
                {"ids": ids},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_fan_lists(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanListIndex:
        """List fan lists — ``GET /partner/v1/accounts/{creatorId}/fan-lists``; scopes ``read:subscribers``.
        """
        return _t.cast(
            "_s.FanListIndex",
            self._transport.call(
                "listFanLists",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def create_fan_list(
        self,
        creator_id: str,
        body: _s.FanListNameRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.CustomFanListEnvelope:
        """Create a fan list — ``POST /partner/v1/accounts/{creatorId}/fan-lists``; scopes
        ``write:subscribers``.
        """
        return _t.cast(
            "_s.CustomFanListEnvelope",
            self._transport.call(
                "createFanList",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_fan_list(
        self,
        creator_id: str,
        list_key: _s.FanListKey,
        *,
        take: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanListDetail:
        """List fan list members — ``GET /partner/v1/accounts/{creatorId}/fan-lists/{listKey}``; scopes
        ``read:subscribers``.
        """
        return _t.cast(
            "_s.FanListDetail",
            self._transport.call(
                "getFanList",
                {"creator_id": creator_id, "list_key": list_key},
                {"take": take, "cursor": cursor},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_get_fan_list(
        self,
        creator_id: str,
        list_key: _s.FanListKey,
        *,
        take: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.FanListDetailItemsItem]:
        """Every ``items`` item of ``get_fan_list``, page after page (follows ``nextCursor`` into ``cursor``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.get_fan_list(
                    creator_id,
                    list_key,
                    take=take,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, cursor)

    def rename_fan_list(
        self,
        creator_id: str,
        list_key: _s.FanListKey,
        body: _s.FanListNameRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.CustomFanListEnvelope:
        """Rename a fan list — ``PATCH /partner/v1/accounts/{creatorId}/fan-lists/{listKey}``; scopes
        ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.CustomFanListEnvelope",
            self._transport.call(
                "renameFanList",
                {"creator_id": creator_id, "list_key": list_key},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def delete_fan_list(
        self,
        creator_id: str,
        list_key: _s.FanListKey,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Delete a fan list — ``DELETE /partner/v1/accounts/{creatorId}/fan-lists/{listKey}``; scopes
        ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "deleteFanList",
            {"creator_id": creator_id, "list_key": list_key},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def add_fan_list_members(
        self,
        creator_id: str,
        list_key: _s.FanListKey,
        body: _s.FanRefsRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanListMembersAdded:
        """Add fans to a list — ``POST /partner/v1/accounts/{creatorId}/fan-lists/{listKey}/members``; scopes
        ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanListMembersAdded",
            self._transport.call(
                "addFanListMembers",
                {"creator_id": creator_id, "list_key": list_key},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def remove_fan_list_members(
        self,
        creator_id: str,
        list_key: _s.FanListKey,
        body: _s.FanRefsRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanListMembersRemoved:
        """Remove fans from a list — ``POST
        /partner/v1/accounts/{creatorId}/fan-lists/{listKey}/members/remove``; scopes
        ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanListMembersRemoved",
            self._transport.call(
                "removeFanListMembers",
                {"creator_id": creator_id, "list_key": list_key},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_fans(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanPage:
        """List fans — ``GET /partner/v1/accounts/{creatorId}/fans``; scopes ``read:subscribers``."""
        return _t.cast(
            "_s.FanPage",
            self._transport.call(
                "listFans",
                {"creator_id": creator_id},
                {"take": take, "cursor": cursor},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_fans(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.Fan]:
        """Every ``items`` item of ``list_fans``, page after page (follows ``nextCursor`` into ``cursor``)."""
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_fans(
                    creator_id,
                    take=take,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, cursor)

    def mute_fan(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanEnvelope:
        """Mute a fan — ``PUT /partner/v1/accounts/{creatorId}/fans/{fanRef}/mute``; scopes
        ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanEnvelope",
            self._transport.call(
                "muteFan",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def unmute_fan(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanEnvelope:
        """Unmute a fan — ``DELETE /partner/v1/accounts/{creatorId}/fans/{fanRef}/mute``; scopes
        ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanEnvelope",
            self._transport.call(
                "unmuteFan",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def set_fan_nickname(
        self,
        creator_id: str,
        fan_ref: str,
        body: _s.FanNicknameRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanEnvelope:
        """Set a fan's nickname — ``PUT /partner/v1/accounts/{creatorId}/fans/{fanRef}/nickname``; scopes
        ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanEnvelope",
            self._transport.call(
                "setFanNickname",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def clear_fan_nickname(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanEnvelope:
        """Remove a fan's nickname — ``DELETE /partner/v1/accounts/{creatorId}/fans/{fanRef}/nickname``;
        scopes ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanEnvelope",
            self._transport.call(
                "clearFanNickname",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_fan_notes(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanNoteList:
        """List notes about a fan — ``GET /partner/v1/accounts/{creatorId}/fans/{fanRef}/notes``; scopes
        ``read:notes``.
        """
        return _t.cast(
            "_s.FanNoteList",
            self._transport.call(
                "listFanNotes",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def create_fan_note(
        self,
        creator_id: str,
        fan_ref: str,
        body: _s.FanNoteRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanNoteEnvelope:
        """Create a note about a fan — ``POST /partner/v1/accounts/{creatorId}/fans/{fanRef}/notes``; scopes
        ``write:notes``.
        """
        return _t.cast(
            "_s.FanNoteEnvelope",
            self._transport.call(
                "createFanNote",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def edit_fan_note(
        self,
        creator_id: str,
        fan_ref: str,
        note_ref: str,
        body: _s.FanNoteRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanNoteEnvelope:
        """Edit a note — ``PUT /partner/v1/accounts/{creatorId}/fans/{fanRef}/notes/{noteRef}``; scopes
        ``write:notes``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanNoteEnvelope",
            self._transport.call(
                "editFanNote",
                {"creator_id": creator_id, "fan_ref": fan_ref, "note_ref": note_ref},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def delete_fan_note(
        self,
        creator_id: str,
        fan_ref: str,
        note_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Delete a note — ``DELETE /partner/v1/accounts/{creatorId}/fans/{fanRef}/notes/{noteRef}``; scopes
        ``write:notes``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "deleteFanNote",
            {"creator_id": creator_id, "fan_ref": fan_ref, "note_ref": note_ref},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def favourite_fan_note(
        self,
        creator_id: str,
        fan_ref: str,
        note_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanNoteEnvelope:
        """Mark a note as favourite — ``PUT
        /partner/v1/accounts/{creatorId}/fans/{fanRef}/notes/{noteRef}/favourite``; scopes ``write:notes``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanNoteEnvelope",
            self._transport.call(
                "favouriteFanNote",
                {"creator_id": creator_id, "fan_ref": fan_ref, "note_ref": note_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def unfavourite_fan_note(
        self,
        creator_id: str,
        fan_ref: str,
        note_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanNoteEnvelope:
        """Remove a note from favourites — ``DELETE
        /partner/v1/accounts/{creatorId}/fans/{fanRef}/notes/{noteRef}/favourite``; scopes ``write:notes``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanNoteEnvelope",
            self._transport.call(
                "unfavouriteFanNote",
                {"creator_id": creator_id, "fan_ref": fan_ref, "note_ref": note_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_fan_counts(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanCounts:
        """Get fan counts — ``GET /partner/v1/accounts/{creatorId}/fans/counts``; scopes ``read:subscribers``.
        """
        return _t.cast(
            "_s.FanCounts",
            self._transport.call(
                "getFanCounts",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_fan_presence(
        self,
        creator_id: str,
        *,
        buyer_refs: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanPresenceResult:
        """Get fan presence — ``GET /partner/v1/accounts/{creatorId}/fans/presence``; scopes
        ``read:presence``.
        """
        return _t.cast(
            "_s.FanPresenceResult",
            self._transport.call(
                "getFanPresence",
                {"creator_id": creator_id},
                {"buyerRefs": buyer_refs},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_top_fans(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.TopFanList:
        """List top fans — ``GET /partner/v1/accounts/{creatorId}/fans/top``; scopes
        ``read:subscribers:spend``.
        """
        return _t.cast(
            "_s.TopFanList",
            self._transport.call(
                "listTopFans",
                {"creator_id": creator_id},
                {"limit": limit},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_subscribers(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SubscriberPage:
        """List active subscribers — ``GET /partner/v1/accounts/{creatorId}/subscribers``; scopes
        ``read:subscribers``.
        """
        return _t.cast(
            "_s.SubscriberPage",
            self._transport.call(
                "listSubscribers",
                {"creator_id": creator_id},
                {"skip": skip, "take": take},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_subscribers(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        skip: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> OffsetPaginator[_s.Subscriber]:
        """Every ``items`` item of ``list_subscribers``, page after page (``skip`` advances by the items
        received).
        """
        def fetch(page_skip: int | None) -> Page[_t.Any]:
            return parse_page(
                self.list_subscribers(
                    creator_id,
                    take=take,
                    skip=page_skip,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
            )

        return OffsetPaginator(fetch, skip, take)

    # ── Media ──────────────────────────────────────────────────────────────────────────────────────────────

    def list_media_assets(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        library: _t.Literal["public", "private"] | None = None,
        kind: _s.MediaKind | None = None,
        tag_id: str | None = None,
        album_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAssetPage | _s.VaultPage:
        """List media assets — ``GET /partner/v1/accounts/{creatorId}/media/assets``; scopes ``read:media``.
        """
        return _t.cast(
            "_s.MediaAssetPage | _s.VaultPage",
            self._transport.call(
                "listMediaAssets",
                {"creator_id": creator_id},
                {
                    "skip": skip,
                    "take": take,
                    "library": library,
                    "kind": kind,
                    "tagId": tag_id,
                    "albumId": album_id,
                },
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_media_assets(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        library: _t.Literal["public", "private"] | None = None,
        kind: _s.MediaKind | None = None,
        tag_id: str | None = None,
        album_id: str | None = None,
        skip: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> OffsetPaginator[_s.VaultAsset]:
        """Every ``items`` item of ``list_media_assets``, page after page (``skip`` advances by the items
        received).
        """
        def fetch(page_skip: int | None) -> Page[_t.Any]:
            return parse_page(
                self.list_media_assets(
                    creator_id,
                    take=take,
                    library=library,
                    kind=kind,
                    tag_id=tag_id,
                    album_id=album_id,
                    skip=page_skip,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
            )

        return OffsetPaginator(fetch, skip, take)

    def delete_media_asset(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AssetDeleted:
        """Delete a media asset — ``DELETE /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}``;
        scopes ``delete:media``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AssetDeleted",
            self._transport.call(
                "deleteMediaAsset",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def archive_media_asset(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AssetLifecycleResult:
        """Archive a media asset — ``POST
        /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/archive``; scopes ``write:media``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.AssetLifecycleResult",
            self._transport.call(
                "archiveMediaAsset",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def fetch_media_asset_bytes(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        grant: str,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> bytes:
        """Download a media rendition — ``GET
        /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/bytes``; scopes ``read:media``.
        """
        return self._transport.call_bytes(
            "fetchMediaAssetBytes",
            {"creator_id": creator_id, "media_asset_id": media_asset_id},
            {"grant": grant},
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def create_media_fetch_grant(
        self,
        creator_id: str,
        media_asset_id: str,
        body: _s.CreateMediaFetchGrantRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaFetchGrant:
        """Create a media fetch grant — ``POST
        /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/fetch-grant``; scopes ``read:media``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaFetchGrant",
            self._transport.call(
                "createMediaFetchGrant",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def restore_media_asset(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AssetLifecycleResult:
        """Restore a media asset — ``POST
        /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/restore``; scopes ``write:media``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.AssetLifecycleResult",
            self._transport.call(
                "restoreMediaAsset",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def create_upload_session(
        self,
        creator_id: str,
        body: _s.CreateUploadRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.UploadSessionCreated:
        """Create an upload session — ``POST /partner/v1/accounts/{creatorId}/media/uploads``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.UploadSessionCreated",
            self._transport.call(
                "createUploadSession",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def abort_upload_session(
        self,
        creator_id: str,
        upload_session_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Cancel an upload session — ``POST
        /partner/v1/accounts/{creatorId}/media/uploads/{uploadSessionId}/abort``; scopes ``write:media``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "abortUploadSession",
            {"creator_id": creator_id, "upload_session_id": upload_session_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def finalize_upload_session(
        self,
        creator_id: str,
        upload_session_id: str,
        *,
        body: _s.FinalizeUploadRequest | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FinalizedUpload:
        """Complete an upload session — ``POST
        /partner/v1/accounts/{creatorId}/media/uploads/{uploadSessionId}/finalize``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FinalizedUpload",
            self._transport.call(
                "finalizeUploadSession",
                {"creator_id": creator_id, "upload_session_id": upload_session_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def sign_upload_parts(
        self,
        creator_id: str,
        upload_session_id: str,
        body: _s.SignUploadPartsRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SignedUploadParts:
        """Generate upload part URLs — ``POST
        /partner/v1/accounts/{creatorId}/media/uploads/{uploadSessionId}/parts``; scopes ``write:media``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.SignedUploadParts",
            self._transport.call(
                "signUploadParts",
                {"creator_id": creator_id, "upload_session_id": upload_session_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Media vault ────────────────────────────────────────────────────────────────────────────────────────

    def get_media_asset(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAssetDetail:
        """Get a media asset — ``GET /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}``; scopes
        ``read:media``.
        """
        return _t.cast(
            "_s.MediaAssetDetail",
            self._transport.call(
                "getMediaAsset",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_media_albums(
        self,
        creator_id: str,
        *,
        q: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        archived: _t.Literal["true", "false"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbumPage:
        """List albums — ``GET /partner/v1/accounts/{creatorId}/media/albums``; scopes ``read:media``."""
        return _t.cast(
            "_s.MediaAlbumPage",
            self._transport.call(
                "listMediaAlbums",
                {"creator_id": creator_id},
                {"q": q, "limit": limit, "cursor": cursor, "archived": archived},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_media_albums(
        self,
        creator_id: str,
        *,
        q: str | None = None,
        limit: int | None = None,
        archived: _t.Literal["true", "false"] | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.MediaAlbum]:
        """Every ``items`` item of ``list_media_albums``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_media_albums(
                    creator_id,
                    q=q,
                    limit=limit,
                    archived=archived,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, cursor)

    def create_media_album(
        self,
        creator_id: str,
        body: _s.CreateMediaAlbumRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbum:
        """Create an album — ``POST /partner/v1/accounts/{creatorId}/media/albums``; scopes ``write:media``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaAlbum",
            self._transport.call(
                "createMediaAlbum",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_media_album(
        self,
        creator_id: str,
        album_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbum:
        """Get an album — ``GET /partner/v1/accounts/{creatorId}/media/albums/{albumId}``; scopes
        ``read:media``.
        """
        return _t.cast(
            "_s.MediaAlbum",
            self._transport.call(
                "getMediaAlbum",
                {"creator_id": creator_id, "album_id": album_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def update_media_album(
        self,
        creator_id: str,
        album_id: str,
        body: _s.UpdateMediaAlbumRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbum:
        """Update an album — ``PATCH /partner/v1/accounts/{creatorId}/media/albums/{albumId}``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaAlbum",
            self._transport.call(
                "updateMediaAlbum",
                {"creator_id": creator_id, "album_id": album_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def delete_media_album(
        self,
        creator_id: str,
        album_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Delete an album — ``DELETE /partner/v1/accounts/{creatorId}/media/albums/{albumId}``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "deleteMediaAlbum",
            {"creator_id": creator_id, "album_id": album_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def archive_media_album(
        self,
        creator_id: str,
        album_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbumLifecycle:
        """Archive an album — ``POST /partner/v1/accounts/{creatorId}/media/albums/{albumId}/archive``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaAlbumLifecycle",
            self._transport.call(
                "archiveMediaAlbum",
                {"creator_id": creator_id, "album_id": album_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_media_album_assets(
        self,
        creator_id: str,
        album_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbumAssetPage:
        """List an album's assets — ``GET /partner/v1/accounts/{creatorId}/media/albums/{albumId}/assets``;
        scopes ``read:media``.
        """
        return _t.cast(
            "_s.MediaAlbumAssetPage",
            self._transport.call(
                "listMediaAlbumAssets",
                {"creator_id": creator_id, "album_id": album_id},
                {"limit": limit, "cursor": cursor},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_media_album_assets(
        self,
        creator_id: str,
        album_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[dict[str, _t.Any]]:
        """Every ``items`` item of ``list_media_album_assets``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_media_album_assets(
                    creator_id,
                    album_id,
                    limit=limit,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, cursor)

    def add_media_album_asset(
        self,
        creator_id: str,
        album_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbumMembership:
        """Add an asset to an album — ``PUT
        /partner/v1/accounts/{creatorId}/media/albums/{albumId}/assets/{mediaAssetId}``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaAlbumMembership",
            self._transport.call(
                "addMediaAlbumAsset",
                {"creator_id": creator_id, "album_id": album_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def remove_media_album_asset(
        self,
        creator_id: str,
        album_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Remove an asset from an album — ``DELETE
        /partner/v1/accounts/{creatorId}/media/albums/{albumId}/assets/{mediaAssetId}``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "removeMediaAlbumAsset",
            {"creator_id": creator_id, "album_id": album_id, "media_asset_id": media_asset_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def restore_media_album(
        self,
        creator_id: str,
        album_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbumLifecycle:
        """Restore an album — ``POST /partner/v1/accounts/{creatorId}/media/albums/{albumId}/restore``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaAlbumLifecycle",
            self._transport.call(
                "restoreMediaAlbum",
                {"creator_id": creator_id, "album_id": album_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def set_media_asset_asking_price(
        self,
        creator_id: str,
        media_asset_id: str,
        body: _s.MediaAssetAskingPriceRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAssetAskingPrice:
        """Set an asset's asking price — ``PUT
        /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/asking-price``; scopes
        ``write:media``, ``money:media``; needs action approval: may raise ``ApprovalRequiredError`` —
        re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MediaAssetAskingPrice",
            self._transport.call(
                "setMediaAssetAskingPrice",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_media_asset_maturity(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAssetMaturity:
        """Get an asset's maturity — ``GET
        /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/maturity``; scopes ``read:media``.
        """
        return _t.cast(
            "_s.MediaAssetMaturity",
            self._transport.call(
                "getMediaAssetMaturity",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_media_asset_tags(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaTagItems:
        """List an asset's tags — ``GET /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/tags``;
        scopes ``read:media``.
        """
        return _t.cast(
            "_s.MediaTagItems",
            self._transport.call(
                "listMediaAssetTags",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def assign_media_asset_tag(
        self,
        creator_id: str,
        media_asset_id: str,
        tag_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaTagAssignment:
        """Tag an asset — ``PUT /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/tags/{tagId}``;
        scopes ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaTagAssignment",
            self._transport.call(
                "assignMediaAssetTag",
                {"creator_id": creator_id, "media_asset_id": media_asset_id, "tag_id": tag_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def unassign_media_asset_tag(
        self,
        creator_id: str,
        media_asset_id: str,
        tag_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Remove a tag from an asset — ``DELETE
        /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/tags/{tagId}``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "unassignMediaAssetTag",
            {"creator_id": creator_id, "media_asset_id": media_asset_id, "tag_id": tag_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def list_media_asset_usage(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        kind: _t.Literal["content", "direct_message", "order_delivery"],
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAssetUsagePage:
        """List an asset's usage — ``GET /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/usage``;
        scopes ``read:media``.
        """
        return _t.cast(
            "_s.MediaAssetUsagePage",
            self._transport.call(
                "listMediaAssetUsage",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                {"kind": kind, "limit": limit, "cursor": cursor},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_media_asset_usage(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        kind: _t.Literal["content", "direct_message", "order_delivery"],
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[dict[str, _t.Any]]:
        """Every ``items`` item of ``list_media_asset_usage``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_media_asset_usage(
                    creator_id,
                    media_asset_id,
                    kind=kind,
                    limit=limit,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, cursor)

    def get_media_asset_statuses(
        self,
        creator_id: str,
        *,
        ids: str,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAssetStatuses:
        """Get media asset statuses — ``GET /partner/v1/accounts/{creatorId}/media/assets/status``; scopes
        ``read:media``.
        """
        return _t.cast(
            "_s.MediaAssetStatuses",
            self._transport.call(
                "getMediaAssetStatuses",
                {"creator_id": creator_id},
                {"ids": ids},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_media_storage(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaStorage:
        """Get vault storage — ``GET /partner/v1/accounts/{creatorId}/media/storage``; scopes ``read:media``.
        """
        return _t.cast(
            "_s.MediaStorage",
            self._transport.call(
                "getMediaStorage",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_media_tags(
        self,
        creator_id: str,
        *,
        q: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        archived: _t.Literal["true", "false"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaTagPage:
        """List tags — ``GET /partner/v1/accounts/{creatorId}/media/tags``; scopes ``read:media``."""
        return _t.cast(
            "_s.MediaTagPage",
            self._transport.call(
                "listMediaTags",
                {"creator_id": creator_id},
                {"q": q, "limit": limit, "cursor": cursor, "archived": archived},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_media_tags(
        self,
        creator_id: str,
        *,
        q: str | None = None,
        limit: int | None = None,
        archived: _t.Literal["true", "false"] | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.MediaTag]:
        """Every ``items`` item of ``list_media_tags``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_media_tags(
                    creator_id,
                    q=q,
                    limit=limit,
                    archived=archived,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, cursor)

    def create_media_tag(
        self,
        creator_id: str,
        body: _s.MediaTagNameRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaTag:
        """Create a tag — ``POST /partner/v1/accounts/{creatorId}/media/tags``; scopes ``write:media``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaTag",
            self._transport.call(
                "createMediaTag",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def rename_media_tag(
        self,
        creator_id: str,
        tag_id: str,
        body: _s.MediaTagNameRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaTag:
        """Rename a tag — ``PATCH /partner/v1/accounts/{creatorId}/media/tags/{tagId}``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaTag",
            self._transport.call(
                "renameMediaTag",
                {"creator_id": creator_id, "tag_id": tag_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def delete_media_tag(
        self,
        creator_id: str,
        tag_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Delete a tag — ``DELETE /partner/v1/accounts/{creatorId}/media/tags/{tagId}``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "deleteMediaTag",
            {"creator_id": creator_id, "tag_id": tag_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    # ── Content ────────────────────────────────────────────────────────────────────────────────────────────

    def delete_own_content_comment(
        self,
        creator_id: str,
        comment_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.DeleteOwnContentCommentResponse:
        """Withdraw the creator's own comment — ``DELETE
        /partner/v1/accounts/{creatorId}/comments/{commentId}``; scopes ``write:content``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.DeleteOwnContentCommentResponse",
            self._transport.call(
                "deleteOwnContentComment",
                {"creator_id": creator_id, "comment_id": comment_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_content(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        status: _s.ContentStatus | None = None,
        scheduled: _t.Literal["true"] | None = None,
        review: _s.ListContentReview | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ContentPage:
        """List content items — ``GET /partner/v1/accounts/{creatorId}/content``; scopes ``read:content``."""
        return _t.cast(
            "_s.ContentPage",
            self._transport.call(
                "listContent",
                {"creator_id": creator_id},
                {"skip": skip, "take": take, "status": status, "scheduled": scheduled, "review": review},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_content(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        status: _s.ContentStatus | None = None,
        scheduled: _t.Literal["true"] | None = None,
        review: _s.ListContentReview | None = None,
        skip: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> OffsetPaginator[_s.ContentPageItemsItem]:
        """Every ``items`` item of ``list_content``, page after page (``skip`` advances by the items
        received).
        """
        def fetch(page_skip: int | None) -> Page[_t.Any]:
            return parse_page(
                self.list_content(
                    creator_id,
                    take=take,
                    status=status,
                    scheduled=scheduled,
                    review=review,
                    skip=page_skip,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
            )

        return OffsetPaginator(fetch, skip, take)

    def create_content(
        self,
        creator_id: str,
        body: _s.CreateContentRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ContentCreated:
        """Create a content item — ``POST /partner/v1/accounts/{creatorId}/content``; scopes
        ``write:content``; needs action approval when it sets ``priceCents``, ``isGated``, ``currency``:
        may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.ContentCreated",
            self._transport.call(
                "createContent",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_content(
        self,
        creator_id: str,
        content_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ContentItemEnvelope:
        """Get a content item — ``GET /partner/v1/accounts/{creatorId}/content/{contentId}``; scopes
        ``read:content``.
        """
        return _t.cast(
            "_s.ContentItemEnvelope",
            self._transport.call(
                "getContent",
                {"creator_id": creator_id, "content_id": content_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def update_content(
        self,
        creator_id: str,
        content_id: str,
        body: _s.UpdateContentRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ContentItemEnvelope:
        """Update a content item — ``PATCH /partner/v1/accounts/{creatorId}/content/{contentId}``; scopes
        ``write:content``; needs action approval when it sets ``priceCents``, ``currency``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.ContentItemEnvelope",
            self._transport.call(
                "updateContent",
                {"creator_id": creator_id, "content_id": content_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def delete_content(
        self,
        creator_id: str,
        content_id: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.DeleteContentResponse:
        """Delete a content item — ``DELETE /partner/v1/accounts/{creatorId}/content/{contentId}``; scopes
        ``delete:content``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.DeleteContentResponse",
            self._transport.call(
                "deleteContent",
                {"creator_id": creator_id, "content_id": content_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def list_content_attachments(
        self,
        creator_id: str,
        content_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ListContentAttachmentsResponse:
        """List a content item's attachments — ``GET
        /partner/v1/accounts/{creatorId}/content/{contentId}/attachments``; scopes ``read:content``.
        """
        return _t.cast(
            "_s.ListContentAttachmentsResponse",
            self._transport.call(
                "listContentAttachments",
                {"creator_id": creator_id, "content_id": content_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def attach_content_media(
        self,
        creator_id: str,
        content_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ContentAttachmentEnvelope:
        """Attach a vault asset — ``PUT
        /partner/v1/accounts/{creatorId}/content/{contentId}/attachments/{mediaAssetId}``; scopes
        ``write:content``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ContentAttachmentEnvelope",
            self._transport.call(
                "attachContentMedia",
                {"creator_id": creator_id, "content_id": content_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def detach_content_media(
        self,
        creator_id: str,
        content_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Detach a vault asset — ``DELETE
        /partner/v1/accounts/{creatorId}/content/{contentId}/attachments/{mediaAssetId}``; scopes
        ``write:content``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "detachContentMedia",
            {"creator_id": creator_id, "content_id": content_id, "media_asset_id": media_asset_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def reorder_content_attachments(
        self,
        creator_id: str,
        content_id: str,
        body: _s.ReorderContentAttachmentsRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ReorderContentAttachmentsResponse:
        """Reorder a content item's attachments — ``PUT
        /partner/v1/accounts/{creatorId}/content/{contentId}/attachments/order``; scopes ``write:content``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ReorderContentAttachmentsResponse",
            self._transport.call(
                "reorderContentAttachments",
                {"creator_id": creator_id, "content_id": content_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_content_comments(
        self,
        creator_id: str,
        content_id: str,
        *,
        page_size: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ListContentCommentsResponse:
        """List comments on a post — ``GET /partner/v1/accounts/{creatorId}/content/{contentId}/comments``;
        scopes ``read:content``.
        """
        return _t.cast(
            "_s.ListContentCommentsResponse",
            self._transport.call(
                "listContentComments",
                {"creator_id": creator_id, "content_id": content_id},
                {"pageSize": page_size, "cursor": cursor},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_content_comments(
        self,
        creator_id: str,
        content_id: str,
        *,
        page_size: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.ContentComment]:
        """Every ``items`` item of ``list_content_comments``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_content_comments(
                    creator_id,
                    content_id,
                    page_size=page_size,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, cursor)

    def reply_to_content_comment(
        self,
        creator_id: str,
        content_id: str,
        body: _s.ReplyToContentCommentRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ContentCommentWritten:
        """Create a comment as the creator — ``POST
        /partner/v1/accounts/{creatorId}/content/{contentId}/comments``; scopes ``write:content``.
        """
        return _t.cast(
            "_s.ContentCommentWritten",
            self._transport.call(
                "replyToContentComment",
                {"creator_id": creator_id, "content_id": content_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def remove_content_comment(
        self,
        creator_id: str,
        content_id: str,
        comment_id: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.RemoveContentCommentResponse:
        """Remove a comment from a post — ``DELETE
        /partner/v1/accounts/{creatorId}/content/{contentId}/comments/{commentId}``; scopes
        ``delete:comments``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.RemoveContentCommentResponse",
            self._transport.call(
                "removeContentComment",
                {"creator_id": creator_id, "content_id": content_id, "comment_id": comment_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def schedule_content(
        self,
        creator_id: str,
        content_id: str,
        body: _s.ScheduleContentRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ScheduleContentResponse:
        """Schedule or reschedule a draft — ``PUT
        /partner/v1/accounts/{creatorId}/content/{contentId}/schedule``; scopes ``write:content``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ScheduleContentResponse",
            self._transport.call(
                "scheduleContent",
                {"creator_id": creator_id, "content_id": content_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def unschedule_content(
        self,
        creator_id: str,
        content_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Cancel a draft's schedule — ``DELETE
        /partner/v1/accounts/{creatorId}/content/{contentId}/schedule``; scopes ``write:content``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        self._transport.call(
            "unscheduleContent",
            {"creator_id": creator_id, "content_id": content_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    def get_account_profile(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ProfileEnvelope:
        """Get the creator's profile — ``GET /partner/v1/accounts/{creatorId}/profile``; scopes
        ``read:profile``.
        """
        return _t.cast(
            "_s.ProfileEnvelope",
            self._transport.call(
                "getAccountProfile",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def update_account_profile(
        self,
        creator_id: str,
        body: _s.UpdateProfileRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ProfileEnvelope:
        """Update the creator's profile — ``PATCH /partner/v1/accounts/{creatorId}/profile``; scopes
        ``write:profile``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ProfileEnvelope",
            self._transport.call(
                "updateAccountProfile",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_storefront(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get the storefront — ``GET /partner/v1/accounts/{creatorId}/storefront``; scopes ``read:profile``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            self._transport.call(
                "getStorefront",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def update_storefront(
        self,
        creator_id: str,
        body: dict[str, _t.Any],
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Update the storefront — ``PATCH /partner/v1/accounts/{creatorId}/storefront``; scopes
        ``write:profile``; needs action approval when it sets ``defaultAmountCents``,
        ``suggestedAmountsCents``, ``minAmountCents``, ``maxAmountCents``, ``currency``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            self._transport.call(
                "updateStorefront",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def rotate_storefront_link(
        self,
        creator_id: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Rotate the storefront link — ``POST /partner/v1/accounts/{creatorId}/storefront/rotate-link``;
        scopes ``delete:storefront_link``; needs action approval: may raise ``ApprovalRequiredError`` —
        re-send with ``approval_id=``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            self._transport.call(
                "rotateStorefrontLink",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_subscription_plan(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get subscription plan — ``GET /partner/v1/accounts/{creatorId}/subscription-plan``; scopes
        ``read:profile``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            self._transport.call(
                "getSubscriptionPlan",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def create_subscription_plan_version(
        self,
        creator_id: str,
        body: _s.CreateSubscriptionPlanVersionRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Create a subscription price version — ``POST
        /partner/v1/accounts/{creatorId}/subscription-plan/versions``; scopes ``money:subscription``; needs
        action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            self._transport.call(
                "createSubscriptionPlanVersion",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    # ── Analytics ──────────────────────────────────────────────────────────────────────────────────────────

    def get_account_health(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get account health — ``GET /partner/v1/accounts/{creatorId}/account-health``; scopes
        ``read:analytics``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            self._transport.call(
                "getAccountHealth",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_earnings_goal(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get the earnings goal — ``GET /partner/v1/accounts/{creatorId}/earnings-goal``; scopes
        ``read:revenue``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            self._transport.call(
                "getEarningsGoal",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def set_earnings_goal(
        self,
        creator_id: str,
        body: _s.SetEarningsGoalRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Set the earnings goal — ``PUT /partner/v1/accounts/{creatorId}/earnings-goal``; scopes
        ``write:goals``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            self._transport.call(
                "setEarningsGoal",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def reset_earnings_goal(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Remove the earnings goal — ``DELETE /partner/v1/accounts/{creatorId}/earnings-goal``; scopes
        ``write:goals``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            self._transport.call(
                "resetEarningsGoal",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_economics_terms(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get economics terms — ``GET /partner/v1/accounts/{creatorId}/economics-terms``; scopes
        ``read:revenue``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            self._transport.call(
                "getEconomicsTerms",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_insights(
        self,
        creator_id: str,
        *,
        range: _t.Literal["7d", "30d", "90d", "all"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get earnings insights — ``GET /partner/v1/accounts/{creatorId}/insights``; scopes ``read:revenue``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            self._transport.call(
                "getInsights",
                {"creator_id": creator_id},
                {"range": range},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_insights_feed(
        self,
        creator_id: str,
        *,
        range: _t.Literal["7d", "30d", "90d", "all"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get feed impressions — ``GET /partner/v1/accounts/{creatorId}/insights/feed``; scopes
        ``read:analytics``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            self._transport.call(
                "listInsightsFeed",
                {"creator_id": creator_id},
                {"range": range},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_sales_summary(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get the sales summary — ``GET /partner/v1/accounts/{creatorId}/sales-summary``; scopes
        ``read:revenue``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            self._transport.call(
                "getSalesSummary",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_subscriber_count(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get the subscriber count — ``GET /partner/v1/accounts/{creatorId}/subscriber-count``; scopes
        ``read:analytics``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            self._transport.call(
                "getSubscriberCount",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Links ──────────────────────────────────────────────────────────────────────────────────────────────

    def list_marketing_links(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        before: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketingLinkPage:
        """List marketing links — ``GET /partner/v1/accounts/{creatorId}/links``; scopes ``read:links``."""
        return _t.cast(
            "_s.MarketingLinkPage",
            self._transport.call(
                "listMarketingLinks",
                {"creator_id": creator_id},
                {"limit": limit, "before": before},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def create_marketing_link(
        self,
        creator_id: str,
        body: _s.CreateMarketingLinkRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketingLinkEnvelope:
        """Create a marketing link — ``POST /partner/v1/accounts/{creatorId}/links``; scopes ``write:links``.
        """
        return _t.cast(
            "_s.MarketingLinkEnvelope",
            self._transport.call(
                "createMarketingLink",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_marketing_link(
        self,
        creator_id: str,
        ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketingLinkEnvelope:
        """Get a marketing link — ``GET /partner/v1/accounts/{creatorId}/links/{ref}``; scopes ``read:links``.
        """
        return _t.cast(
            "_s.MarketingLinkEnvelope",
            self._transport.call(
                "getMarketingLink",
                {"creator_id": creator_id, "ref": ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def update_marketing_link(
        self,
        creator_id: str,
        ref: str,
        body: _s.UpdateMarketingLinkRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketingLinkEnvelope:
        """Update a marketing link — ``PATCH /partner/v1/accounts/{creatorId}/links/{ref}``; scopes
        ``write:links``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MarketingLinkEnvelope",
            self._transport.call(
                "updateMarketingLink",
                {"creator_id": creator_id, "ref": ref},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Orders ─────────────────────────────────────────────────────────────────────────────────────────────

    def list_creator_order_conversations(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.OrderConversationPage:
        """List order conversations — ``GET /partner/v1/accounts/{creatorId}/order-conversations``; scopes
        ``read:orders``.
        """
        return _t.cast(
            "_s.OrderConversationPage",
            self._transport.call(
                "listCreatorOrderConversations",
                {"creator_id": creator_id},
                {"skip": skip, "take": take},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_creator_order_conversations(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        skip: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> OffsetPaginator[_s.OrderConversationRow]:
        """Every ``items`` item of ``list_creator_order_conversations``, page after page (``skip`` advances by
        the items received).
        """
        def fetch(page_skip: int | None) -> Page[_t.Any]:
            return parse_page(
                self.list_creator_order_conversations(
                    creator_id,
                    take=take,
                    skip=page_skip,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
            )

        return OffsetPaginator(fetch, skip, take)

    def mark_creator_order_conversation_read(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.OkResult:
        """Mark an order conversation read — ``POST
        /partner/v1/accounts/{creatorId}/order-conversations/{conversationId}/read``; scopes
        ``write:orders``.
        """
        return _t.cast(
            "_s.OkResult",
            self._transport.call(
                "markCreatorOrderConversationRead",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def list_creator_order_counterparts(
        self,
        creator_id: str,
        *,
        orders: str,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.OrderCounterparts:
        """List the buyers in order conversations — ``GET
        /partner/v1/accounts/{creatorId}/order-conversations/counterparts``; scopes ``read:orders``.
        """
        return _t.cast(
            "_s.OrderCounterparts",
            self._transport.call(
                "listCreatorOrderCounterparts",
                {"creator_id": creator_id},
                {"orders": orders},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_creator_orders(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SellerOrderPage:
        """List orders — ``GET /partner/v1/accounts/{creatorId}/orders``; scopes ``read:orders``."""
        return _t.cast(
            "_s.SellerOrderPage",
            self._transport.call(
                "listCreatorOrders",
                {"creator_id": creator_id},
                {"skip": skip, "take": take},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_creator_orders(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        skip: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> OffsetPaginator[_s.SellerOrderRow]:
        """Every ``orders`` item of ``list_creator_orders``, page after page (``skip`` advances by the items
        received).
        """
        def fetch(page_skip: int | None) -> Page[_t.Any]:
            return parse_page(
                self.list_creator_orders(
                    creator_id,
                    take=take,
                    skip=page_skip,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "orders",
            )

        return OffsetPaginator(fetch, skip, take)

    def get_creator_order(
        self,
        creator_id: str,
        order_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SellerOrder:
        """Get an order — ``GET /partner/v1/accounts/{creatorId}/orders/{orderId}``; scopes ``read:orders``.
        """
        return _t.cast(
            "_s.SellerOrder",
            self._transport.call(
                "getCreatorOrder",
                {"creator_id": creator_id, "order_id": order_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def acknowledge_creator_order(
        self,
        creator_id: str,
        order_id: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AcknowledgedResult:
        """Acknowledge an order — ``POST /partner/v1/accounts/{creatorId}/orders/{orderId}/acknowledgement``;
        scopes ``write:orders:fulfilment``; needs action approval: may raise ``ApprovalRequiredError`` —
        re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AcknowledgedResult",
            self._transport.call(
                "acknowledgeCreatorOrder",
                {"creator_id": creator_id, "order_id": order_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_creator_order_claims(
        self,
        creator_id: str,
        order_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.OrderClaimsView:
        """Get an order's claims — ``GET /partner/v1/accounts/{creatorId}/orders/{orderId}/claims``; scopes
        ``read:orders``.
        """
        return _t.cast(
            "_s.OrderClaimsView",
            self._transport.call(
                "getCreatorOrderClaims",
                {"creator_id": creator_id, "order_id": order_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def respond_to_creator_order_claim(
        self,
        creator_id: str,
        order_id: str,
        claim_ref: str,
        body: _s.ClaimResponseRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.RecordedResult:
        """Reply to a buyer's claim — ``POST
        /partner/v1/accounts/{creatorId}/orders/{orderId}/claims/{claimRef}/response``; scopes
        ``write:orders``.
        """
        return _t.cast(
            "_s.RecordedResult",
            self._transport.call(
                "respondToCreatorOrderClaim",
                {"creator_id": creator_id, "order_id": order_id, "claim_ref": claim_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def deliver_creator_order(
        self,
        creator_id: str,
        order_id: str,
        *,
        body: _s.DeliveryRequest | None = None,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.DeliveryResult:
        """Deliver an order — ``POST /partner/v1/accounts/{creatorId}/orders/{orderId}/delivery``; scopes
        ``write:orders``.
        """
        return _t.cast(
            "_s.DeliveryResult",
            self._transport.call(
                "deliverCreatorOrder",
                {"creator_id": creator_id, "order_id": order_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_creator_order_thread(
        self,
        creator_id: str,
        order_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.PartnerOrderThread:
        """Get an order's conversation — ``GET /partner/v1/accounts/{creatorId}/orders/{orderId}/messages``;
        scopes ``read:orders``.
        """
        return _t.cast(
            "_s.PartnerOrderThread",
            self._transport.call(
                "getCreatorOrderThread",
                {"creator_id": creator_id, "order_id": order_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def send_creator_order_message(
        self,
        creator_id: str,
        order_id: str,
        body: _s.PartnerOrderMessageRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.PartnerOrderMessageEnvelope:
        """Send an order message — ``POST /partner/v1/accounts/{creatorId}/orders/{orderId}/messages``; scopes
        ``write:orders``.
        """
        return _t.cast(
            "_s.PartnerOrderMessageEnvelope",
            self._transport.call(
                "sendCreatorOrderMessage",
                {"creator_id": creator_id, "order_id": order_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def list_creator_refund_requests(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.RefundRequestQueue:
        """List refund requests — ``GET /partner/v1/accounts/{creatorId}/refund-requests``; scopes
        ``read:orders``.
        """
        return _t.cast(
            "_s.RefundRequestQueue",
            self._transport.call(
                "listCreatorRefundRequests",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Marketplace ────────────────────────────────────────────────────────────────────────────────────────

    def list_marketplace_deals(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDealPage:
        """List deals — ``GET /partner/v1/accounts/{creatorId}/marketplace/deals``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDealPage",
            self._transport.call(
                "listMarketplaceDeals",
                {"creator_id": creator_id},
                {"limit": limit, "cursor": cursor},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_marketplace_deals(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.MarketplaceDeal]:
        """Every ``items`` item of ``list_marketplace_deals``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_marketplace_deals(
                    creator_id,
                    limit=limit,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, cursor)

    def record_marketplace_deal(
        self,
        creator_id: str,
        body: _s.RecordMarketplaceDealRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Record a deal — ``POST /partner/v1/accounts/{creatorId}/marketplace/deals``; scopes
        ``money:marketplace``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "recordMarketplaceDeal",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_marketplace_deal(
        self,
        creator_id: str,
        deal_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDeal:
        """Get a deal — ``GET /partner/v1/accounts/{creatorId}/marketplace/deals/{dealRef}``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDeal",
            self._transport.call(
                "getMarketplaceDeal",
                {"creator_id": creator_id, "deal_ref": deal_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_marketplace_deal_order(
        self,
        creator_id: str,
        deal_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Get a deal's order — ``GET /partner/v1/accounts/{creatorId}/marketplace/deals/{dealRef}/order``;
        scopes ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "getMarketplaceDealOrder",
                {"creator_id": creator_id, "deal_ref": deal_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_marketplace_listings(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        state: _t.Literal["DRAFT", "PUBLISHED", "PAUSED", "ARCHIVED"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListingPage:
        """List listings — ``GET /partner/v1/accounts/{creatorId}/marketplace/listings``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceListingPage",
            self._transport.call(
                "listMarketplaceListings",
                {"creator_id": creator_id},
                {"limit": limit, "cursor": cursor, "state": state},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_marketplace_listings(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        state: _t.Literal["DRAFT", "PUBLISHED", "PAUSED", "ARCHIVED"] | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.MarketplaceListing]:
        """Every ``items`` item of ``list_marketplace_listings``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_marketplace_listings(
                    creator_id,
                    limit=limit,
                    state=state,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, cursor)

    def create_marketplace_listing(
        self,
        creator_id: str,
        body: _s.CreateMarketplaceListingRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Create a listing — ``POST /partner/v1/accounts/{creatorId}/marketplace/listings``; scopes
        ``money:marketplace``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            self._transport.call(
                "createMarketplaceListing",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_marketplace_listing(
        self,
        creator_id: str,
        listing_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Get a listing — ``GET /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            self._transport.call(
                "getMarketplaceListing",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def archive_marketplace_listing(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.MarketplaceVersionRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Archive a listing — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/archive``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            self._transport.call(
                "archiveMarketplaceListing",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def set_marketplace_listing_cover(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.SetMarketplaceListingCoverRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Set a listing's cover image — ``PUT
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/cover``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            self._transport.call(
                "setMarketplaceListingCover",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_marketplace_listing_offer(
        self,
        creator_id: str,
        listing_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Get a listing's tiers and add-ons — ``GET
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/offer``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "getMarketplaceListingOffer",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def replace_marketplace_listing_offer(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.ReplaceMarketplaceListingOfferRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Replace a listing's tiers and add-ons — ``PUT
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/offer``; scopes
        ``write:marketplace``; needs action approval when it sets ``packages[].price``, ``addons[].price``:
        may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "replaceMarketplaceListingOffer",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def pause_marketplace_listing(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.MarketplaceVersionRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Pause a listing — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/pause``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            self._transport.call(
                "pauseMarketplaceListing",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def update_marketplace_listing_presentation(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.UpdateMarketplaceListingPresentationRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Replace a listing's presentation — ``PATCH
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/presentation``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            self._transport.call(
                "updateMarketplaceListingPresentation",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def publish_marketplace_listing(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.MarketplaceVersionRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Publish a listing — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/publish``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            self._transport.call(
                "publishMarketplaceListing",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_marketplace_listing_samples(
        self,
        creator_id: str,
        listing_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Get a listing's samples — ``GET
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/samples``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "getMarketplaceListingSamples",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def replace_marketplace_listing_samples(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.ReplaceMarketplaceListingSamplesRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Replace a listing's samples — ``PUT
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/samples``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "replaceMarketplaceListingSamples",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def update_marketplace_listing_terms(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.UpdateMarketplaceListingTermsRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Replace a listing's terms — ``PATCH
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/terms``; scopes
        ``write:marketplace``; needs action approval when it sets ``terms.price``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            self._transport.call(
                "updateMarketplaceListingTerms",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def list_marketplace_negotiation_summaries(
        self,
        creator_id: str,
        *,
        proposals: str,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """List negotiation summaries — ``GET
        /partner/v1/accounts/{creatorId}/marketplace/negotiation-summaries``; scopes ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "listMarketplaceNegotiationSummaries",
                {"creator_id": creator_id},
                {"proposals": proposals},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_marketplace_seller_delivery(
        self,
        creator_id: str,
        order_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Get an order's delivery — ``GET
        /partner/v1/accounts/{creatorId}/marketplace/orders/{orderRef}/delivery``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "getMarketplaceSellerDelivery",
                {"creator_id": creator_id, "order_ref": order_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_marketplace_negotiations(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        state: _t.Literal["OPEN", "ACCEPTED", "DECLINED", "WITHDRAWN"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceNegotiationPage:
        """List negotiations — ``GET /partner/v1/accounts/{creatorId}/marketplace/proposals``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceNegotiationPage",
            self._transport.call(
                "listMarketplaceNegotiations",
                {"creator_id": creator_id},
                {"limit": limit, "cursor": cursor, "state": state},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_marketplace_negotiations(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        state: _t.Literal["OPEN", "ACCEPTED", "DECLINED", "WITHDRAWN"] | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.MarketplaceNegotiation]:
        """Every ``items`` item of ``list_marketplace_negotiations``, page after page (follows ``nextCursor``
        into ``cursor``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_marketplace_negotiations(
                    creator_id,
                    limit=limit,
                    state=state,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, cursor)

    def open_marketplace_negotiation(
        self,
        creator_id: str,
        body: _s.OpenMarketplaceNegotiationRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Open a negotiation — ``POST /partner/v1/accounts/{creatorId}/marketplace/proposals``; scopes
        ``money:marketplace``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "openMarketplaceNegotiation",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_marketplace_negotiation(
        self,
        creator_id: str,
        proposal_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceNegotiation:
        """Get a negotiation — ``GET /partner/v1/accounts/{creatorId}/marketplace/proposals/{proposalRef}``;
        scopes ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceNegotiation",
            self._transport.call(
                "getMarketplaceNegotiation",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def accept_marketplace_negotiation(
        self,
        creator_id: str,
        proposal_ref: str,
        body: _s.MarketplaceNegotiationTransitionRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Accept a negotiation offer — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/proposals/{proposalRef}/accept``; scopes
        ``money:marketplace``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "acceptMarketplaceNegotiation",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def counter_marketplace_negotiation(
        self,
        creator_id: str,
        proposal_ref: str,
        body: _s.CounterMarketplaceNegotiationRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Send a counter-offer — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/proposals/{proposalRef}/counter``; scopes
        ``money:marketplace``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "counterMarketplaceNegotiation",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def decline_marketplace_negotiation(
        self,
        creator_id: str,
        proposal_ref: str,
        body: _s.MarketplaceNegotiationTransitionRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Decline a negotiation offer — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/proposals/{proposalRef}/decline``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "declineMarketplaceNegotiation",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def list_marketplace_negotiation_offers(
        self,
        creator_id: str,
        proposal_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """List a negotiation's offers — ``GET
        /partner/v1/accounts/{creatorId}/marketplace/proposals/{proposalRef}/offers``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "listMarketplaceNegotiationOffers",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def withdraw_marketplace_negotiation(
        self,
        creator_id: str,
        proposal_ref: str,
        body: _s.MarketplaceNegotiationTransitionRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Withdraw a negotiation offer — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/proposals/{proposalRef}/withdraw``; scopes
        ``money:marketplace``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "withdrawMarketplaceNegotiation",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def list_marketplace_inbox_requests(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        state: _t.Literal["DRAFT", "OPEN", "CLOSED"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceCustomRequestPage:
        """List custom requests — ``GET /partner/v1/accounts/{creatorId}/marketplace/requests/inbox``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceCustomRequestPage",
            self._transport.call(
                "listMarketplaceInboxRequests",
                {"creator_id": creator_id},
                {"limit": limit, "cursor": cursor, "state": state},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_marketplace_inbox_requests(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        state: _t.Literal["DRAFT", "OPEN", "CLOSED"] | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> Paginator[_s.MarketplaceCustomRequest]:
        """Every ``items`` item of ``list_marketplace_inbox_requests``, page after page (follows
        ``nextCursor`` into ``cursor``).
        """
        def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                self.list_marketplace_inbox_requests(
                    creator_id,
                    limit=limit,
                    state=state,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return Paginator(fetch, cursor)

    def get_marketplace_inbox_request(
        self,
        creator_id: str,
        request_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceInboxRequest:
        """Get a custom request — ``GET
        /partner/v1/accounts/{creatorId}/marketplace/requests/inbox/{requestRef}``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceInboxRequest",
            self._transport.call(
                "getMarketplaceInboxRequest",
                {"creator_id": creator_id, "request_ref": request_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def decline_marketplace_inbox_request(
        self,
        creator_id: str,
        request_ref: str,
        body: _s.MarketplaceVersionRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Decline a custom request — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/requests/inbox/{requestRef}/decline``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "declineMarketplaceInboxRequest",
                {"creator_id": creator_id, "request_ref": request_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def list_marketplace_matches(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """List invitations — ``GET /partner/v1/accounts/{creatorId}/marketplace/requests/matches``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "listMarketplaceMatches",
                {"creator_id": creator_id},
                {"limit": limit},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_marketplace_match(
        self,
        creator_id: str,
        match_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Get an invitation — ``GET
        /partner/v1/accounts/{creatorId}/marketplace/requests/matches/{matchRef}``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "getMarketplaceMatch",
                {"creator_id": creator_id, "match_ref": match_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def accept_marketplace_match(
        self,
        creator_id: str,
        match_ref: str,
        body: _s.MarketplaceEmptyRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Accept an invitation — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/requests/matches/{matchRef}/accept``; scopes
        ``money:marketplace``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "acceptMarketplaceMatch",
                {"creator_id": creator_id, "match_ref": match_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def decline_marketplace_match(
        self,
        creator_id: str,
        match_ref: str,
        body: _s.MarketplaceEmptyRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Decline an invitation — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/requests/matches/{matchRef}/decline``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "declineMarketplaceMatch",
                {"creator_id": creator_id, "match_ref": match_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_marketplace_workspace(
        self,
        creator_id: str,
        *,
        states: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Get the marketplace workspace — ``GET /partner/v1/accounts/{creatorId}/marketplace/workspace``;
        scopes ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "getMarketplaceWorkspace",
                {"creator_id": creator_id},
                {"states": states},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_marketplace_workspace_counts(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Get the workspace counts — ``GET /partner/v1/accounts/{creatorId}/marketplace/workspace/counts``;
        scopes ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            self._transport.call(
                "getMarketplaceWorkspaceCounts",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── AI ─────────────────────────────────────────────────────────────────────────────────────────────────

    def list_ai_automations(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiItems:
        """List AI automations — ``GET /partner/v1/accounts/{creatorId}/ai/automations``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiItems",
            self._transport.call(
                "listAiAutomations",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def create_ai_automation(
        self,
        creator_id: str,
        body: _s.AiAutomationCreateRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiAutomation:
        """Create an AI automation — ``POST /partner/v1/accounts/{creatorId}/ai/automations``; scopes
        ``write:ai``, ``write:automations``; needs action approval: may raise ``ApprovalRequiredError`` —
        re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiAutomation",
            self._transport.call(
                "createAiAutomation",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_ai_automation(
        self,
        creator_id: str,
        automation_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiAutomation:
        """Get an AI automation — ``GET /partner/v1/accounts/{creatorId}/ai/automations/{automationRef}``;
        scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiAutomation",
            self._transport.call(
                "getAiAutomation",
                {"creator_id": creator_id, "automation_ref": automation_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_ai_automation_events(
        self,
        creator_id: str,
        automation_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiItems:
        """List an automation's changes — ``GET
        /partner/v1/accounts/{creatorId}/ai/automations/{automationRef}/events``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiItems",
            self._transport.call(
                "listAiAutomationEvents",
                {"creator_id": creator_id, "automation_ref": automation_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_ai_automation_projection(
        self,
        creator_id: str,
        automation_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiOpaqueObject:
        """Preview an automation run — ``GET
        /partner/v1/accounts/{creatorId}/ai/automations/{automationRef}/projection``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiOpaqueObject",
            self._transport.call(
                "getAiAutomationProjection",
                {"creator_id": creator_id, "automation_ref": automation_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def publish_ai_automation_revision(
        self,
        creator_id: str,
        automation_ref: str,
        body: _s.AiAutomationRevisionRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiAutomation:
        """Publish an AI automation edit — ``POST
        /partner/v1/accounts/{creatorId}/ai/automations/{automationRef}/revisions``; scopes ``write:ai``,
        ``write:automations``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiAutomation",
            self._transport.call(
                "publishAiAutomationRevision",
                {"creator_id": creator_id, "automation_ref": automation_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def list_ai_automation_runs_for(
        self,
        creator_id: str,
        automation_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiItems:
        """List an automation's runs — ``GET
        /partner/v1/accounts/{creatorId}/ai/automations/{automationRef}/runs``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiItems",
            self._transport.call(
                "listAiAutomationRunsFor",
                {"creator_id": creator_id, "automation_ref": automation_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def run_ai_automation_now(
        self,
        creator_id: str,
        automation_ref: str,
        body: _s.AiAutomationRunRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiOpaqueObject:
        """Run an AI automation now — ``POST
        /partner/v1/accounts/{creatorId}/ai/automations/{automationRef}/runs``; scopes ``write:ai``,
        ``write:automations``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiOpaqueObject",
            self._transport.call(
                "runAiAutomationNow",
                {"creator_id": creator_id, "automation_ref": automation_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def set_ai_automation_state(
        self,
        creator_id: str,
        automation_ref: str,
        body: _s.AiAutomationStateRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiAutomation:
        """Change an AI automation's state — ``POST
        /partner/v1/accounts/{creatorId}/ai/automations/{automationRef}/state``; scopes ``write:ai``,
        ``write:automations``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiAutomation",
            self._transport.call(
                "setAiAutomationState",
                {"creator_id": creator_id, "automation_ref": automation_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_ai_automation_capabilities(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiAutomationCapabilities:
        """Get AI automation vocabularies — ``GET
        /partner/v1/accounts/{creatorId}/ai/automations/capabilities``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiAutomationCapabilities",
            self._transport.call(
                "getAiAutomationCapabilities",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_ai_automation_runs(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiItems:
        """List recent AI automation runs — ``GET /partner/v1/accounts/{creatorId}/ai/automations/runs``;
        scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiItems",
            self._transport.call(
                "listAiAutomationRuns",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_ai_automation_run(
        self,
        creator_id: str,
        run_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiOpaqueObject:
        """Get an AI automation run — ``GET /partner/v1/accounts/{creatorId}/ai/automations/runs/{runRef}``;
        scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiOpaqueObject",
            self._transport.call(
                "getAiAutomationRun",
                {"creator_id": creator_id, "run_ref": run_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def cancel_ai_automation_run(
        self,
        creator_id: str,
        run_ref: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiOpaqueObject:
        """Stop an AI automation run — ``POST
        /partner/v1/accounts/{creatorId}/ai/automations/runs/{runRef}/cancel``; scopes ``write:ai``,
        ``write:automations``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiOpaqueObject",
            self._transport.call(
                "cancelAiAutomationRun",
                {"creator_id": creator_id, "run_ref": run_ref},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def approve_ai_copilot_proposal(
        self,
        creator_id: str,
        proposal_ref: str,
        *,
        body: _s.AiCopilotProposalApproveRequest | None = None,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiCopilotProposalDecision:
        """Approve a copilot proposal — ``POST
        /partner/v1/accounts/{creatorId}/ai/copilot/proposals/{proposalRef}/approve``; scopes ``write:ai``;
        needs action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiCopilotProposalDecision",
            self._transport.call(
                "approveAiCopilotProposal",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def reject_ai_copilot_proposal(
        self,
        creator_id: str,
        proposal_ref: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiCopilotProposalDecision:
        """Reject a copilot proposal — ``POST
        /partner/v1/accounts/{creatorId}/ai/copilot/proposals/{proposalRef}/reject``; scopes ``write:ai``;
        needs action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiCopilotProposalDecision",
            self._transport.call(
                "rejectAiCopilotProposal",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def submit_ai_copilot_turn(
        self,
        creator_id: str,
        body: _s.AiCopilotTurnRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiCopilotTurnEnvelope:
        """Submit a copilot turn — ``POST /partner/v1/accounts/{creatorId}/ai/copilot/turns``; scopes
        ``write:ai``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiCopilotTurnEnvelope",
            self._transport.call(
                "submitAiCopilotTurn",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_ai_copilot_turn(
        self,
        creator_id: str,
        turn_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiCopilotTurnEnvelope:
        """Get a copilot turn — ``GET /partner/v1/accounts/{creatorId}/ai/copilot/turns/{turnRef}``; scopes
        ``read:ai``.
        """
        return _t.cast(
            "_s.AiCopilotTurnEnvelope",
            self._transport.call(
                "getAiCopilotTurn",
                {"creator_id": creator_id, "turn_ref": turn_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def submit_ai_voice(
        self,
        creator_id: str,
        body: _s.AiVoiceRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiVoiceAccepted:
        """Generate speech — ``POST /partner/v1/accounts/{creatorId}/ai/copilot/voice``; scopes ``write:ai``,
        ``write:ai:voice``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiVoiceAccepted",
            self._transport.call(
                "submitAiVoice",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def send_ai_fan_reply(
        self,
        creator_id: str,
        body: _s.AiFanReplySendRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiFanReplySent:
        """Send an AI-assisted fan reply — ``POST /partner/v1/accounts/{creatorId}/ai/fan-replies/sends``;
        scopes ``write:ai``, ``write:messages``; needs action approval: may raise ``ApprovalRequiredError``
        — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiFanReplySent",
            self._transport.call(
                "sendAiFanReply",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def create_ai_fan_reply_suggestion(
        self,
        creator_id: str,
        body: _s.AiFanReplySuggestionRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiFanReplySuggestionAccepted:
        """Draft a reply to a fan — ``POST /partner/v1/accounts/{creatorId}/ai/fan-replies/suggestions``;
        scopes ``write:ai``, ``read:messages``; needs action approval: may raise ``ApprovalRequiredError``
        — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiFanReplySuggestionAccepted",
            self._transport.call(
                "createAiFanReplySuggestion",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_ai_fan_reply_suggestion(
        self,
        creator_id: str,
        suggestion_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiFanReplySuggestion:
        """Get a drafted reply — ``GET
        /partner/v1/accounts/{creatorId}/ai/fan-replies/suggestions/{suggestionRef}``; scopes ``read:ai``,
        ``read:messages``.
        """
        return _t.cast(
            "_s.AiFanReplySuggestion",
            self._transport.call(
                "getAiFanReplySuggestion",
                {"creator_id": creator_id, "suggestion_ref": suggestion_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def get_ai_identity_minimal(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiIdentityMinimalEnvelope:
        """Get the creator's AI identity — ``GET /partner/v1/accounts/{creatorId}/ai/identity``; scopes
        ``read:ai``.
        """
        return _t.cast(
            "_s.AiIdentityMinimalEnvelope",
            self._transport.call(
                "getAiIdentityMinimal",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def create_ai_studio_image(
        self,
        creator_id: str,
        body: _s.AiStudioImageRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiGenerationEnvelope:
        """Generate an AI image — ``POST /partner/v1/accounts/{creatorId}/ai/studio/images``; scopes
        ``write:ai``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiGenerationEnvelope",
            self._transport.call(
                "createAiStudioImage",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_ai_studio_image(
        self,
        creator_id: str,
        generation_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiGenerationEnvelope:
        """Get an image generation — ``GET
        /partner/v1/accounts/{creatorId}/ai/studio/images/{generationRef}``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiGenerationEnvelope",
            self._transport.call(
                "getAiStudioImage",
                {"creator_id": creator_id, "generation_ref": generation_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def cancel_ai_studio_image(
        self,
        creator_id: str,
        generation_ref: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiStudioCancelResult:
        """Cancel an image generation — ``POST
        /partner/v1/accounts/{creatorId}/ai/studio/images/{generationRef}/cancel``; scopes ``write:ai``;
        needs action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiStudioCancelResult",
            self._transport.call(
                "cancelAiStudioImage",
                {"creator_id": creator_id, "generation_ref": generation_ref},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_ai_studio_image_family(
        self,
        creator_id: str,
        generation_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiGenerationList:
        """List an image generation's family — ``GET
        /partner/v1/accounts/{creatorId}/ai/studio/images/{generationRef}/family``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiGenerationList",
            self._transport.call(
                "getAiStudioImageFamily",
                {"creator_id": creator_id, "generation_ref": generation_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def reroll_ai_studio_image(
        self,
        creator_id: str,
        generation_ref: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiGenerationEnvelope:
        """Request an image reroll — ``POST
        /partner/v1/accounts/{creatorId}/ai/studio/images/{generationRef}/rerolls``; scopes ``write:ai``;
        needs action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiGenerationEnvelope",
            self._transport.call(
                "rerollAiStudioImage",
                {"creator_id": creator_id, "generation_ref": generation_ref},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def vary_ai_studio_image(
        self,
        creator_id: str,
        generation_ref: str,
        body: _s.AiStudioVariationRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiGenerationEnvelope:
        """Request an image variation — ``POST
        /partner/v1/accounts/{creatorId}/ai/studio/images/{generationRef}/variations``; scopes
        ``write:ai``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiGenerationEnvelope",
            self._transport.call(
                "varyAiStudioImage",
                {"creator_id": creator_id, "generation_ref": generation_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def list_ai_studio_presets(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiStudioPresets:
        """List AI image presets — ``GET /partner/v1/accounts/{creatorId}/ai/studio/presets``; scopes
        ``read:ai``.
        """
        return _t.cast(
            "_s.AiStudioPresets",
            self._transport.call(
                "listAiStudioPresets",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def list_ai_workflows(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowList:
        """List workflow recipes — ``GET /partner/v1/accounts/{creatorId}/ai/workflows``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiWorkflowList",
            self._transport.call(
                "listAiWorkflows",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def create_ai_workflow(
        self,
        creator_id: str,
        body: _s.AiWorkflowDefinitionRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowEnvelope:
        """Create a workflow recipe — ``POST /partner/v1/accounts/{creatorId}/ai/workflows``; scopes
        ``write:ai``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiWorkflowEnvelope",
            self._transport.call(
                "createAiWorkflow",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_ai_workflow(
        self,
        creator_id: str,
        workflow_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowEnvelope:
        """Get a workflow recipe — ``GET /partner/v1/accounts/{creatorId}/ai/workflows/{workflowRef}``; scopes
        ``read:ai``.
        """
        return _t.cast(
            "_s.AiWorkflowEnvelope",
            self._transport.call(
                "getAiWorkflow",
                {"creator_id": creator_id, "workflow_ref": workflow_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def publish_ai_workflow_revision(
        self,
        creator_id: str,
        workflow_ref: str,
        body: _s.AiWorkflowDefinitionRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowEnvelope:
        """Publish a new workflow revision — ``POST
        /partner/v1/accounts/{creatorId}/ai/workflows/{workflowRef}/revisions``; scopes ``write:ai``; needs
        action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiWorkflowEnvelope",
            self._transport.call(
                "publishAiWorkflowRevision",
                {"creator_id": creator_id, "workflow_ref": workflow_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_ai_workflow_revision(
        self,
        creator_id: str,
        workflow_ref: str,
        revision: int,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowEnvelope:
        """Get a workflow revision — ``GET
        /partner/v1/accounts/{creatorId}/ai/workflows/{workflowRef}/revisions/{revision}``; scopes
        ``read:ai``.
        """
        return _t.cast(
            "_s.AiWorkflowEnvelope",
            self._transport.call(
                "getAiWorkflowRevision",
                {"creator_id": creator_id, "workflow_ref": workflow_ref, "revision": revision},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def remix_ai_workflow(
        self,
        creator_id: str,
        body: _s.AiWorkflowRemixRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowEnvelope:
        """Create a recipe from a run — ``POST /partner/v1/accounts/{creatorId}/ai/workflows/remixes``; scopes
        ``write:ai``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiWorkflowEnvelope",
            self._transport.call(
                "remixAiWorkflow",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def list_ai_workflow_runs(
        self,
        creator_id: str,
        *,
        workflow: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowRunList:
        """List workflow runs — ``GET /partner/v1/accounts/{creatorId}/ai/workflows/runs``; scopes
        ``read:ai``.
        """
        return _t.cast(
            "_s.AiWorkflowRunList",
            self._transport.call(
                "listAiWorkflowRuns",
                {"creator_id": creator_id},
                {"workflow": workflow},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def start_ai_workflow_run(
        self,
        creator_id: str,
        body: _s.AiWorkflowRunRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowRunEnvelope:
        """Start a workflow run — ``POST /partner/v1/accounts/{creatorId}/ai/workflows/runs``; scopes
        ``write:ai``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiWorkflowRunEnvelope",
            self._transport.call(
                "startAiWorkflowRun",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    def get_ai_workflow_run(
        self,
        creator_id: str,
        run_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowRunEnvelope:
        """Get a workflow run — ``GET /partner/v1/accounts/{creatorId}/ai/workflows/runs/{runRef}``; scopes
        ``read:ai``.
        """
        return _t.cast(
            "_s.AiWorkflowRunEnvelope",
            self._transport.call(
                "getAiWorkflowRun",
                {"creator_id": creator_id, "run_ref": run_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def rerun_ai_workflow_run(
        self,
        creator_id: str,
        run_ref: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowRunEnvelope:
        """Run a workflow revision again — ``POST
        /partner/v1/accounts/{creatorId}/ai/workflows/runs/{runRef}/reruns``; scopes ``write:ai``; needs
        action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiWorkflowRunEnvelope",
            self._transport.call(
                "rerunAiWorkflowRun",
                {"creator_id": creator_id, "run_ref": run_ref},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )


class AsyncOperations:
    """Every application operation, asyncio (260; see the module docstring)."""

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    # ── Application ────────────────────────────────────────────────────────────────────────────────────────

    async def get_application_capabilities(
        self,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.Capabilities:
        """Get capabilities — ``GET /partner/v1/app/capabilities``."""
        return _t.cast(
            "_s.Capabilities",
            await self._transport.call(
                "getApplicationCapabilities",
                {},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_application_me(
        self,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ApplicationMe:
        """Get the calling application — ``GET /partner/v1/app/me``."""
        return _t.cast(
            "_s.ApplicationMe",
            await self._transport.call(
                "getApplicationMe",
                {},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Accounts ───────────────────────────────────────────────────────────────────────────────────────────

    async def list_accounts(
        self,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ListAccountsResponse:
        """List creator accounts — ``GET /partner/v1/accounts``."""
        return _t.cast(
            "_s.ListAccountsResponse",
            await self._transport.call(
                "listAccounts",
                {},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Sandbox ────────────────────────────────────────────────────────────────────────────────────────────

    async def simulate_sandbox_interest(
        self,
        creator_id: str,
        body: _s.SandboxSimulateRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SandboxSimulation:
        """Simulate buyer interest — ``POST /partner/v1/sandbox/creators/{creatorId}/simulate/interest``;
        scopes ``read:buyer_interest``.
        """
        return _t.cast(
            "_s.SandboxSimulation",
            await self._transport.call(
                "simulateSandboxInterest",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def simulate_sandbox_message(
        self,
        creator_id: str,
        *,
        body: _s.SandboxSimulateRequest | None = None,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SandboxSimulation:
        """Simulate a fan message — ``POST /partner/v1/sandbox/creators/{creatorId}/simulate/message``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.SandboxSimulation",
            await self._transport.call(
                "simulateSandboxMessage",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def simulate_sandbox_order(
        self,
        creator_id: str,
        *,
        body: _s.SandboxSimulateRequest | None = None,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SandboxSimulation:
        """Simulate a custom-request order — ``POST /partner/v1/sandbox/creators/{creatorId}/simulate/order``;
        scopes ``read:orders``.
        """
        return _t.cast(
            "_s.SandboxSimulation",
            await self._transport.call(
                "simulateSandboxOrder",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def simulate_sandbox_ppv_unlock(
        self,
        creator_id: str,
        *,
        body: _s.SandboxSimulateRequest | None = None,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SandboxSimulation:
        """Simulate a pay-per-view unlock — ``POST
        /partner/v1/sandbox/creators/{creatorId}/simulate/ppv-unlock``; scopes ``read:messages``.
        """
        return _t.cast(
            "_s.SandboxSimulation",
            await self._transport.call(
                "simulateSandboxPpvUnlock",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def simulate_sandbox_subscription(
        self,
        creator_id: str,
        *,
        body: _s.SandboxSimulateRequest | None = None,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SandboxSimulation:
        """Simulate a subscription — ``POST /partner/v1/sandbox/creators/{creatorId}/simulate/subscription``;
        scopes ``read:subscribers``.
        """
        return _t.cast(
            "_s.SandboxSimulation",
            await self._transport.call(
                "simulateSandboxSubscription",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def simulate_sandbox_tip(
        self,
        creator_id: str,
        *,
        body: _s.SandboxSimulateRequest | None = None,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SandboxSimulation:
        """Simulate a tip — ``POST /partner/v1/sandbox/creators/{creatorId}/simulate/tip``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.SandboxSimulation",
            await self._transport.call(
                "simulateSandboxTip",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    # ── Events ─────────────────────────────────────────────────────────────────────────────────────────────

    async def list_events(
        self,
        *,
        after: str | None = None,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.EventPage:
        """List events — ``GET /partner/v1/events``."""
        return _t.cast(
            "_s.EventPage",
            await self._transport.call(
                "listEvents",
                {},
                {"after": after, "limit": limit},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_events(
        self,
        *,
        limit: int | None = None,
        after: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.IntegrationEvent]:
        """Every ``items`` item of ``list_events``, page after page (follows ``nextCursor`` into ``after``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_events(
                    limit=limit,
                    after=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, after)

    async def get_event_checkpoint(
        self,
        *,
        consumer: str,
        partitions: str | None = None,
        fencing_token: _s.FencingToken | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.EventCheckpointLease:
        """Acquire or renew a consumer lease — ``GET /partner/v1/events/checkpoints``."""
        return _t.cast(
            "_s.EventCheckpointLease",
            await self._transport.call(
                "getEventCheckpoint",
                {},
                {"consumer": consumer, "partitions": partitions, "fencingToken": fencing_token},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def commit_event_checkpoint(
        self,
        body: _s.EventCheckpointCommitRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.EventCheckpointCommitted:
        """Commit a consumer group checkpoint — ``POST /partner/v1/events/checkpoints``; no Idempotency-Key in
        the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.EventCheckpointCommitted",
            await self._transport.call(
                "commitEventCheckpoint",
                {},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Messaging ──────────────────────────────────────────────────────────────────────────────────────────

    async def list_conversations(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        view: _t.Literal["chat"] | None = None,
        fields: _t.Literal["counters"] | None = None,
        archived: _t.Literal["exclude", "only", "all"] | None = None,
        sort: _t.Literal["recent", "spend", "unanswered"] | None = None,
        q: str | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationInboxPage | _s.ChatConversationPage:
        """List conversations — ``GET /partner/v1/accounts/{creatorId}/conversations``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.ConversationInboxPage | _s.ChatConversationPage",
            await self._transport.call(
                "listConversations",
                {"creator_id": creator_id},
                {
                    "skip": skip,
                    "take": take,
                    "view": view,
                    "fields": fields,
                    "archived": archived,
                    "sort": sort,
                    "q": q,
                    "cursor": cursor,
                },
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_conversations(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        view: _t.Literal["chat"] | None = None,
        fields: _t.Literal["counters"] | None = None,
        archived: _t.Literal["exclude", "only", "all"] | None = None,
        sort: _t.Literal["recent", "spend", "unanswered"] | None = None,
        q: str | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.ConversationInboxRow | _s.ChatConversationRow]:
        """Every ``items`` item of ``list_conversations``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_conversations(
                    creator_id,
                    skip=skip,
                    take=take,
                    view=view,
                    fields=fields,
                    archived=archived,
                    sort=sort,
                    q=q,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, cursor)

    async def get_buyer_context(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BuyerContext:
        """Get the buyer context — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/context``; scopes
        ``read:buyer_context``.
        """
        return _t.cast(
            "_s.BuyerContext",
            await self._transport.call(
                "getBuyerContext",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_messages(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        take: int | None = None,
        before: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessagePage:
        """List messages — ``GET /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages``;
        scopes ``read:messages``.
        """
        return _t.cast(
            "_s.MessagePage",
            await self._transport.call(
                "listMessages",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                {"take": take, "before": before},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_messages(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        take: int | None = None,
        before: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.DirectMessage]:
        """Every ``messages`` item of ``list_messages``, page after page (follows ``nextCursor`` into
        ``before``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_messages(
                    creator_id,
                    conversation_id,
                    take=take,
                    before=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "messages",
                "nextCursor",
            )

        return AsyncPaginator(fetch, before)

    async def send_message(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.SendMessageRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageEnvelope:
        """Send a message — ``POST /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages``;
        scopes ``write:messages``; needs action approval when it sets ``viewOnce``, ``expiresAt``: may
        raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MessageEnvelope",
            await self._transport.call(
                "sendMessage",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_conversation_presence(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.PresenceResult:
        """Get the fan's presence — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/presence``; scopes
        ``read:messages``, ``read:presence``.
        """
        return _t.cast(
            "_s.PresenceResult",
            await self._transport.call(
                "getConversationPresence",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def mark_conversation_read(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarkReadResult:
        """Mark a conversation read — ``POST
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/read``; scopes ``write:messages``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MarkReadResult",
            await self._transport.call(
                "markConversationRead",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Chat ───────────────────────────────────────────────────────────────────────────────────────────────

    async def archive_conversation(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Archive a conversation — ``PUT
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/archive``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "archiveConversation",
            {"creator_id": creator_id, "conversation_id": conversation_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def unarchive_conversation(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Restore an archived conversation — ``DELETE
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/archive``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "unarchiveConversation",
            {"creator_id": creator_id, "conversation_id": conversation_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def get_conversation_block(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BlockState:
        """Get a conversation's block state — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/block``; scopes ``read:messages``.
        """
        return _t.cast(
            "_s.BlockState",
            await self._transport.call(
                "getConversationBlock",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def block_conversation_counterpart(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BlockChange:
        """Block a conversation's fan — ``PUT
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/block``; scopes ``write:blocks``;
        needs action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.BlockChange",
            await self._transport.call(
                "blockConversationCounterpart",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def unblock_conversation_counterpart(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BlockChange:
        """Unblock a conversation's fan — ``DELETE
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/block``; scopes ``write:blocks``;
        needs action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.BlockChange",
            await self._transport.call(
                "unblockConversationCounterpart",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def list_conversation_links(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        before: str | None = None,
        take: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationLinksPage:
        """List a conversation's links — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/links``; scopes ``read:messages``.
        """
        return _t.cast(
            "_s.ConversationLinksPage",
            await self._transport.call(
                "listConversationLinks",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                {"before": before, "take": take},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_conversation_links(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        take: int | None = None,
        before: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.ConversationLinksPageItemsItem]:
        """Every ``items`` item of ``list_conversation_links``, page after page (follows ``nextCursor`` into
        ``before``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_conversation_links(
                    creator_id,
                    conversation_id,
                    take=take,
                    before=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, before)

    async def list_conversation_media(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        before: str | None = None,
        take: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationMediaPage:
        """List a conversation's media — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/media``; scopes ``read:messages``.
        """
        return _t.cast(
            "_s.ConversationMediaPage",
            await self._transport.call(
                "listConversationMedia",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                {"before": before, "take": take},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_conversation_media(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        take: int | None = None,
        before: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.ConversationMediaPageItemsItem]:
        """Every ``items`` item of ``list_conversation_media``, page after page (follows ``nextCursor`` into
        ``before``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_conversation_media(
                    creator_id,
                    conversation_id,
                    take=take,
                    before=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, before)

    async def edit_message(
        self,
        creator_id: str,
        conversation_id: str,
        message_id: str,
        body: _s.EditMessageRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.EditMessageResponse:
        """Edit a message — ``PATCH
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/{messageId}``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.EditMessageResponse",
            await self._transport.call(
                "editMessage",
                {"creator_id": creator_id, "conversation_id": conversation_id, "message_id": message_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def retract_message(
        self,
        creator_id: str,
        conversation_id: str,
        message_id: str,
        *,
        fencing_token: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Withdraw a message — ``DELETE
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/{messageId}``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "retractMessage",
            {"creator_id": creator_id, "conversation_id": conversation_id, "message_id": message_id},
            {"fencingToken": fencing_token},
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def toggle_message_reaction(
        self,
        creator_id: str,
        conversation_id: str,
        message_id: str,
        body: _s.ToggleMessageReactionRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ToggleMessageReactionResponse:
        """Toggle a reaction — ``POST
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/{messageId}/reactions``;
        scopes ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ToggleMessageReactionResponse",
            await self._transport.call(
                "toggleMessageReaction",
                {"creator_id": creator_id, "conversation_id": conversation_id, "message_id": message_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def report_message(
        self,
        creator_id: str,
        conversation_id: str,
        message_id: str,
        body: _s.ReportMessageRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ReportMessageResponse:
        """Report a message — ``POST
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/{messageId}/report``;
        scopes ``write:reports``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.ReportMessageResponse",
            await self._transport.call(
                "reportMessage",
                {"creator_id": creator_id, "conversation_id": conversation_id, "message_id": message_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_message_status(
        self,
        creator_id: str,
        conversation_id: str,
        message_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageStatus:
        """Get a message's status — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/{messageId}/status``;
        scopes ``read:messages``.
        """
        return _t.cast(
            "_s.MessageStatus",
            await self._transport.call(
                "getMessageStatus",
                {"creator_id": creator_id, "conversation_id": conversation_id, "message_id": message_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_messages_after(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        cursor: str,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageForwardPage:
        """List newer messages — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/after``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.MessageForwardPage",
            await self._transport.call(
                "listMessagesAfter",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                {"cursor": cursor, "limit": limit},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_messages_after(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        cursor: str,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.DirectMessage]:
        """Every ``messages`` item of ``list_messages_after``, page after page (follows ``newer`` into
        ``cursor``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_messages_after(
                    creator_id,
                    conversation_id,
                    limit=limit,
                    cursor=page_cursor or cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "messages",
                "newer",
            )

        return AsyncPaginator(fetch, cursor)

    async def search_conversation_messages(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        q: str,
        before: str | None = None,
        take: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageSearchPage:
        """Search a conversation's messages — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/search``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.MessageSearchPage",
            await self._transport.call(
                "searchConversationMessages",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                {"q": q, "before": before, "take": take},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_search_conversation_messages(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        q: str,
        take: int | None = None,
        before: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.MessageSearchPageItemsItem]:
        """Every ``items`` item of ``search_conversation_messages``, page after page (follows ``nextCursor``
        into ``before``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.search_conversation_messages(
                    creator_id,
                    conversation_id,
                    q=q,
                    take=take,
                    before=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, before)

    async def get_message_window(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        anchor: str,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageWindow:
        """Get messages around a message — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/messages/window``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.MessageWindow",
            await self._transport.call(
                "getMessageWindow",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                {"anchor": anchor, "limit": limit},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def mute_conversation_fan(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanLabel:
        """Mute a conversation's fan — ``PUT
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/mute``; scopes ``write:messages``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanLabel",
            await self._transport.call(
                "muteConversationFan",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def unmute_conversation_fan(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanLabel:
        """Unmute a conversation's fan — ``DELETE
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/mute``; scopes ``write:messages``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanLabel",
            await self._transport.call(
                "unmuteConversationFan",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def set_conversation_nickname(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.SetConversationNicknameRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanLabel:
        """Set a fan's nickname — ``PUT
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/nickname``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanLabel",
            await self._transport.call(
                "setConversationNickname",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def pin_message(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.PinMessageRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Pin a message — ``PUT /partner/v1/accounts/{creatorId}/conversations/{conversationId}/pin``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "pinMessage",
            {"creator_id": creator_id, "conversation_id": conversation_id},
            None,
            body,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def unpin_message(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        fencing_token: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Unpin a message — ``DELETE /partner/v1/accounts/{creatorId}/conversations/{conversationId}/pin``;
        scopes ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "unpinMessage",
            {"creator_id": creator_id, "conversation_id": conversation_id},
            {"fencingToken": fencing_token},
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def snooze_conversation(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.SnoozeConversationRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationFanFacets:
        """Snooze a conversation — ``PUT
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/snooze``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ConversationFanFacets",
            await self._transport.call(
                "snoozeConversation",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def unsnooze_conversation(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationFanFacets:
        """Cancel a conversation's snooze — ``DELETE
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/snooze``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ConversationFanFacets",
            await self._transport.call(
                "unsnoozeConversation",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def set_conversation_triage_mark(
        self,
        creator_id: str,
        conversation_id: str,
        mark: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationFanFacets:
        """Set a triage mark — ``PUT
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/triage/{mark}``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ConversationFanFacets",
            await self._transport.call(
                "setConversationTriageMark",
                {"creator_id": creator_id, "conversation_id": conversation_id, "mark": mark},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def clear_conversation_triage_mark(
        self,
        creator_id: str,
        conversation_id: str,
        mark: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationFanFacets:
        """Remove a triage mark — ``DELETE
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/triage/{mark}``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ConversationFanFacets",
            await self._transport.call(
                "clearConversationTriageMark",
                {"creator_id": creator_id, "conversation_id": conversation_id, "mark": mark},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_pinned_conversations(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ListPinnedConversationsResponse:
        """List pinned conversations — ``GET /partner/v1/accounts/{creatorId}/conversations/pinned``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.ListPinnedConversationsResponse",
            await self._transport.call(
                "listPinnedConversations",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_conversation_presence(
        self,
        creator_id: str,
        *,
        conversation_ids: str,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ListConversationPresenceResponse:
        """Get fan presence — ``GET /partner/v1/accounts/{creatorId}/conversations/presence``; scopes
        ``read:messages``, ``read:presence``.
        """
        return _t.cast(
            "_s.ListConversationPresenceResponse",
            await self._transport.call(
                "listConversationPresence",
                {"creator_id": creator_id},
                {"conversationIds": conversation_ids},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_conversation_triage(
        self,
        creator_id: str,
        *,
        ids: str,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.GetConversationTriageResponse:
        """List triage marks — ``GET /partner/v1/accounts/{creatorId}/conversations/triage``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.GetConversationTriageResponse",
            await self._transport.call(
                "getConversationTriage",
                {"creator_id": creator_id},
                {"ids": ids},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_unread_count(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.GetUnreadCountResponse:
        """Get the unread count — ``GET /partner/v1/accounts/{creatorId}/conversations/unread``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.GetUnreadCountResponse",
            await self._transport.call(
                "getUnreadCount",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_fan_block(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BlockState:
        """Get a fan's block state — ``GET /partner/v1/accounts/{creatorId}/fans/{fanRef}/block``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.BlockState",
            await self._transport.call(
                "getFanBlock",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def block_fan(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BlockChange:
        """Block a fan — ``PUT /partner/v1/accounts/{creatorId}/fans/{fanRef}/block``; scopes
        ``write:blocks``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.BlockChange",
            await self._transport.call(
                "blockFan",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def unblock_fan(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BlockChange:
        """Unblock a fan — ``DELETE /partner/v1/accounts/{creatorId}/fans/{fanRef}/block``; scopes
        ``write:blocks``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.BlockChange",
            await self._transport.call(
                "unblockFan",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def open_fan_conversation(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.OpenFanConversationResponse:
        """Open a conversation with a fan — ``POST
        /partner/v1/accounts/{creatorId}/fans/{fanRef}/conversation``; scopes ``write:messages``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.OpenFanConversationResponse",
            await self._transport.call(
                "openFanConversation",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def import_provider_asset(
        self,
        creator_id: str,
        body: _s.ImportProviderAssetRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ProviderAssetImport:
        """Import a GIF or sticker — ``POST /partner/v1/accounts/{creatorId}/media/provider-assets/imports``;
        scopes ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ProviderAssetImport",
            await self._transport.call(
                "importProviderAsset",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def search_provider_assets(
        self,
        creator_id: str,
        *,
        provider: str,
        q: str | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ProviderAssetSearchPage:
        """Search GIFs or stickers — ``GET /partner/v1/accounts/{creatorId}/media/provider-assets/search``;
        scopes ``write:messages``.
        """
        return _t.cast(
            "_s.ProviderAssetSearchPage",
            await self._transport.call(
                "searchProviderAssets",
                {"creator_id": creator_id},
                {"provider": provider, "q": q, "cursor": cursor, "limit": limit},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_search_provider_assets(
        self,
        creator_id: str,
        *,
        provider: str,
        q: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.ProviderAssetSearchPageResultsItem]:
        """Every ``results`` item of ``search_provider_assets``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.search_provider_assets(
                    creator_id,
                    provider=provider,
                    q=q,
                    limit=limit,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "results",
                "nextCursor",
            )

        return AsyncPaginator(fetch, cursor)

    async def list_message_templates(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ListMessageTemplatesResponse:
        """List saved replies — ``GET /partner/v1/accounts/{creatorId}/message-templates``; scopes
        ``read:messages``.
        """
        return _t.cast(
            "_s.ListMessageTemplatesResponse",
            await self._transport.call(
                "listMessageTemplates",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def create_message_template(
        self,
        creator_id: str,
        body: _s.MessageTemplateWrite,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageTemplateEnvelope:
        """Create a saved reply — ``POST /partner/v1/accounts/{creatorId}/message-templates``; scopes
        ``write:messages``; needs action approval when it sets ``unlockPrice``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MessageTemplateEnvelope",
            await self._transport.call(
                "createMessageTemplate",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def update_message_template(
        self,
        creator_id: str,
        template_ref: str,
        body: _s.MessageTemplateWrite,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageTemplateEnvelope:
        """Replace a saved reply — ``PUT /partner/v1/accounts/{creatorId}/message-templates/{templateRef}``;
        scopes ``write:messages``; needs action approval when it sets ``unlockPrice``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MessageTemplateEnvelope",
            await self._transport.call(
                "updateMessageTemplate",
                {"creator_id": creator_id, "template_ref": template_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def delete_message_template(
        self,
        creator_id: str,
        template_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Delete a saved reply — ``DELETE /partner/v1/accounts/{creatorId}/message-templates/{templateRef}``;
        scopes ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "deleteMessageTemplate",
            {"creator_id": creator_id, "template_ref": template_ref},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    # ── Paid messages ──────────────────────────────────────────────────────────────────────────────────────

    async def send_paid_message(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.SendPaidMessageRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.PaidMessageSendResult:
        """Send a pay-per-view message — ``POST
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/paid-messages``; scopes
        ``write:paid_messages``, ``write:messages``; needs action approval: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.PaidMessageSendResult",
            await self._transport.call(
                "sendPaidMessage",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def quote_paid_message(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.PaidMessageQuoteRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.PaidMessageQuoteEnvelope:
        """Quote a price in a conversation — ``POST
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/paid-messages/quote``; scopes
        ``write:paid_messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.PaidMessageQuoteEnvelope",
            await self._transport.call(
                "quotePaidMessage",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def quote_creator_paid_price(
        self,
        creator_id: str,
        body: _s.PaidMessageQuoteRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.PaidMessageQuoteEnvelope:
        """Quote a price without a conversation — ``POST
        /partner/v1/accounts/{creatorId}/paid-messages/quote``; scopes ``write:paid_messages``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.PaidMessageQuoteEnvelope",
            await self._transport.call(
                "quoteCreatorPaidPrice",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Bulk ───────────────────────────────────────────────────────────────────────────────────────────────

    async def bulk_send_messages(
        self,
        body: _s.BulkMessagesRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BulkMessagesResult:
        """Send messages in bulk — ``POST /partner/v1/bulk/messages``; scopes ``write:messages``."""
        return _t.cast(
            "_s.BulkMessagesResult",
            await self._transport.call(
                "bulkSendMessages",
                {},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    # ── Conversation leases ────────────────────────────────────────────────────────────────────────────────

    async def handoff_conversation(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.HandoffRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.HandoffResult:
        """Request a handoff to a person — ``POST
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/handoff``; scopes
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.HandoffResult",
            await self._transport.call(
                "handoffConversation",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_conversation_lease(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationCoordination:
        """Get the coordination state — ``GET
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/lease``; scopes ``read:messages``.
        """
        return _t.cast(
            "_s.ConversationCoordination",
            await self._transport.call(
                "getConversationLease",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def manage_conversation_lease(
        self,
        creator_id: str,
        conversation_id: str,
        body: _s.LeaseRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ConversationLease | _s.ConversationLeaseReleased:
        """Acquire or release a lease — ``POST
        /partner/v1/accounts/{creatorId}/conversations/{conversationId}/lease``; scopes ``write:messages``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ConversationLease | _s.ConversationLeaseReleased",
            await self._transport.call(
                "manageConversationLease",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Mass messages ──────────────────────────────────────────────────────────────────────────────────────

    async def get_mass_message_insights(
        self,
        creator_id: str,
        *,
        range: _t.Literal["7d", "30d", "90d", "all"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessageInsights:
        """Get mass message insights — ``GET /partner/v1/accounts/{creatorId}/mass-message-insights``; scopes
        ``read:mass_messages``.
        """
        return _t.cast(
            "_s.MassMessageInsights",
            await self._transport.call(
                "getMassMessageInsights",
                {"creator_id": creator_id},
                {"range": range},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_mass_messages(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessagePage:
        """List mass messages — ``GET /partner/v1/accounts/{creatorId}/mass-messages``; scopes
        ``read:mass_messages``.
        """
        return _t.cast(
            "_s.MassMessagePage",
            await self._transport.call(
                "listMassMessages",
                {"creator_id": creator_id},
                {"skip": skip, "take": take},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_mass_messages(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        skip: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncOffsetPaginator[_s.MassMessage]:
        """Every ``items`` item of ``list_mass_messages``, page after page (``skip`` advances by the items
        received).
        """
        async def fetch(page_skip: int | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_mass_messages(
                    creator_id,
                    take=take,
                    skip=page_skip,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
            )

        return AsyncOffsetPaginator(fetch, skip, take)

    async def create_mass_message(
        self,
        creator_id: str,
        body: _s.CreateMassMessageRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessageWriteEnvelope:
        """Create a mass message draft — ``POST /partner/v1/accounts/{creatorId}/mass-messages``; scopes
        ``write:mass_messages``; needs action approval when it sets ``price``, ``unlockPrice``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MassMessageWriteEnvelope",
            await self._transport.call(
                "createMassMessage",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_mass_message(
        self,
        creator_id: str,
        mid: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessageEnvelope:
        """Get a mass message — ``GET /partner/v1/accounts/{creatorId}/mass-messages/{mid}``; scopes
        ``read:mass_messages``.
        """
        return _t.cast(
            "_s.MassMessageEnvelope",
            await self._transport.call(
                "getMassMessage",
                {"creator_id": creator_id, "mid": mid},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def update_mass_message(
        self,
        creator_id: str,
        mid: str,
        body: _s.UpdateMassMessageRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessageWriteEnvelope:
        """Replace an unsent mass message — ``PATCH /partner/v1/accounts/{creatorId}/mass-messages/{mid}``;
        scopes ``write:mass_messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MassMessageWriteEnvelope",
            await self._transport.call(
                "updateMassMessage",
                {"creator_id": creator_id, "mid": mid},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def cancel_mass_message(
        self,
        creator_id: str,
        mid: str,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessageEnvelope:
        """Cancel a mass message — ``POST /partner/v1/accounts/{creatorId}/mass-messages/{mid}/cancel``;
        scopes ``write:mass_messages``.
        """
        return _t.cast(
            "_s.MassMessageEnvelope",
            await self._transport.call(
                "cancelMassMessage",
                {"creator_id": creator_id, "mid": mid},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_mass_message_opens(
        self,
        creator_id: str,
        mid: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessageOpens:
        """Get mass message opens — ``GET /partner/v1/accounts/{creatorId}/mass-messages/{mid}/opens``; scopes
        ``read:mass_messages``.
        """
        return _t.cast(
            "_s.MassMessageOpens",
            await self._transport.call(
                "getMassMessageOpens",
                {"creator_id": creator_id, "mid": mid},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def queue_mass_message(
        self,
        creator_id: str,
        mid: str,
        *,
        body: _s.QueueMassMessageRequest | None = None,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MassMessageEnvelope:
        """Queue a mass message — ``POST /partner/v1/accounts/{creatorId}/mass-messages/{mid}/queue``; scopes
        ``write:mass_messages``; needs action approval when it sets ``unlockPrice``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MassMessageEnvelope",
            await self._transport.call(
                "queueMassMessage",
                {"creator_id": creator_id, "mid": mid},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    # ── Automations ────────────────────────────────────────────────────────────────────────────────────────

    async def get_ice_breaker(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.IceBreakerEnvelope:
        """Get the welcome message — ``GET /partner/v1/accounts/{creatorId}/ice-breaker``; scopes
        ``read:ice_breaker``.
        """
        return _t.cast(
            "_s.IceBreakerEnvelope",
            await self._transport.call(
                "getIceBreaker",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def upsert_ice_breaker(
        self,
        creator_id: str,
        body: _s.UpsertIceBreakerRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.IceBreakerEnvelope:
        """Set the welcome message — ``PUT /partner/v1/accounts/{creatorId}/ice-breaker``; scopes
        ``write:ice_breaker``; needs action approval when it sets ``unlockPrice``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.IceBreakerEnvelope",
            await self._transport.call(
                "upsertIceBreaker",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def delete_ice_breaker(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Delete the welcome message — ``DELETE /partner/v1/accounts/{creatorId}/ice-breaker``; scopes
        ``write:ice_breaker``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "deleteIceBreaker",
            {"creator_id": creator_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def list_message_automations(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageAutomationList:
        """List message automations — ``GET /partner/v1/accounts/{creatorId}/message-automations``; scopes
        ``read:automations``.
        """
        return _t.cast(
            "_s.MessageAutomationList",
            await self._transport.call(
                "listMessageAutomations",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_message_automation(
        self,
        creator_id: str,
        trigger: _s.MessageAutomationTrigger,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.GetMessageAutomationResponse:
        """Get a message automation — ``GET /partner/v1/accounts/{creatorId}/message-automations/{trigger}``;
        scopes ``read:automations``.
        """
        return _t.cast(
            "_s.GetMessageAutomationResponse",
            await self._transport.call(
                "getMessageAutomation",
                {"creator_id": creator_id, "trigger": trigger},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def upsert_message_automation(
        self,
        creator_id: str,
        trigger: _s.MessageAutomationTrigger,
        body: _s.UpsertMessageAutomationRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.UpsertMessageAutomationResponse:
        """Set a message automation — ``PUT /partner/v1/accounts/{creatorId}/message-automations/{trigger}``;
        scopes ``write:automations``; needs action approval when it sets ``unlockPrice``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.UpsertMessageAutomationResponse",
            await self._transport.call(
                "upsertMessageAutomation",
                {"creator_id": creator_id, "trigger": trigger},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def delete_message_automation(
        self,
        creator_id: str,
        trigger: _s.MessageAutomationTrigger,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.DeleteMessageAutomationResponse | None:
        """Delete a message automation — ``DELETE
        /partner/v1/accounts/{creatorId}/message-automations/{trigger}``; scopes ``write:automations``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.DeleteMessageAutomationResponse | None",
            await self._transport.call(
                "deleteMessageAutomation",
                {"creator_id": creator_id, "trigger": trigger},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_message_automation_history(
        self,
        creator_id: str,
        trigger: _s.MessageAutomationTrigger,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MessageAutomationHistory:
        """List automation send history — ``GET
        /partner/v1/accounts/{creatorId}/message-automations/{trigger}/history``; scopes
        ``read:automations``.
        """
        return _t.cast(
            "_s.MessageAutomationHistory",
            await self._transport.call(
                "listMessageAutomationHistory",
                {"creator_id": creator_id, "trigger": trigger},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Fans ───────────────────────────────────────────────────────────────────────────────────────────────

    async def list_buyer_interest(
        self,
        creator_id: str,
        *,
        since: str | None = None,
        signal: _s.BuyerInterestSignal | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BuyerInterestPage:
        """List buyer interest — ``GET /partner/v1/accounts/{creatorId}/buyer-interest``; scopes
        ``read:buyer_interest``.
        """
        return _t.cast(
            "_s.BuyerInterestPage",
            await self._transport.call(
                "listBuyerInterest",
                {"creator_id": creator_id},
                {"since": since, "signal": signal, "cursor": cursor, "limit": limit},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_buyer_interest(
        self,
        creator_id: str,
        *,
        since: str | None = None,
        signal: _s.BuyerInterestSignal | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.BuyerInterestSummary]:
        """Every ``items`` item of ``list_buyer_interest``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_buyer_interest(
                    creator_id,
                    since=since,
                    signal=signal,
                    limit=limit,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, cursor)

    async def open_buyer_conversation(
        self,
        creator_id: str,
        buyer_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BuyerConversationOpened:
        """Open a conversation with a buyer — ``POST
        /partner/v1/accounts/{creatorId}/buyers/{buyerRef}/conversation``; scopes ``read:buyer_interest``,
        ``write:messages``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.BuyerConversationOpened",
            await self._transport.call(
                "openBuyerConversation",
                {"creator_id": creator_id, "buyer_ref": buyer_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_buyer_interest(
        self,
        creator_id: str,
        buyer_ref: str,
        *,
        since: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.BuyerInterestDetail:
        """Get a buyer's interest — ``GET /partner/v1/accounts/{creatorId}/buyers/{buyerRef}/interest``;
        scopes ``read:buyer_interest``.
        """
        return _t.cast(
            "_s.BuyerInterestDetail",
            await self._transport.call(
                "getBuyerInterest",
                {"creator_id": creator_id, "buyer_ref": buyer_ref},
                {"since": since},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_conversation_spend(
        self,
        creator_id: str,
        *,
        ids: str,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ListConversationSpendResponse:
        """List fan spend by conversation — ``GET /partner/v1/accounts/{creatorId}/conversations/spend``;
        scopes ``read:subscribers:spend``.
        """
        return _t.cast(
            "_s.ListConversationSpendResponse",
            await self._transport.call(
                "listConversationSpend",
                {"creator_id": creator_id},
                {"ids": ids},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_fan_lists(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanListIndex:
        """List fan lists — ``GET /partner/v1/accounts/{creatorId}/fan-lists``; scopes ``read:subscribers``.
        """
        return _t.cast(
            "_s.FanListIndex",
            await self._transport.call(
                "listFanLists",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def create_fan_list(
        self,
        creator_id: str,
        body: _s.FanListNameRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.CustomFanListEnvelope:
        """Create a fan list — ``POST /partner/v1/accounts/{creatorId}/fan-lists``; scopes
        ``write:subscribers``.
        """
        return _t.cast(
            "_s.CustomFanListEnvelope",
            await self._transport.call(
                "createFanList",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_fan_list(
        self,
        creator_id: str,
        list_key: _s.FanListKey,
        *,
        take: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanListDetail:
        """List fan list members — ``GET /partner/v1/accounts/{creatorId}/fan-lists/{listKey}``; scopes
        ``read:subscribers``.
        """
        return _t.cast(
            "_s.FanListDetail",
            await self._transport.call(
                "getFanList",
                {"creator_id": creator_id, "list_key": list_key},
                {"take": take, "cursor": cursor},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_get_fan_list(
        self,
        creator_id: str,
        list_key: _s.FanListKey,
        *,
        take: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.FanListDetailItemsItem]:
        """Every ``items`` item of ``get_fan_list``, page after page (follows ``nextCursor`` into ``cursor``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.get_fan_list(
                    creator_id,
                    list_key,
                    take=take,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, cursor)

    async def rename_fan_list(
        self,
        creator_id: str,
        list_key: _s.FanListKey,
        body: _s.FanListNameRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.CustomFanListEnvelope:
        """Rename a fan list — ``PATCH /partner/v1/accounts/{creatorId}/fan-lists/{listKey}``; scopes
        ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.CustomFanListEnvelope",
            await self._transport.call(
                "renameFanList",
                {"creator_id": creator_id, "list_key": list_key},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def delete_fan_list(
        self,
        creator_id: str,
        list_key: _s.FanListKey,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Delete a fan list — ``DELETE /partner/v1/accounts/{creatorId}/fan-lists/{listKey}``; scopes
        ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "deleteFanList",
            {"creator_id": creator_id, "list_key": list_key},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def add_fan_list_members(
        self,
        creator_id: str,
        list_key: _s.FanListKey,
        body: _s.FanRefsRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanListMembersAdded:
        """Add fans to a list — ``POST /partner/v1/accounts/{creatorId}/fan-lists/{listKey}/members``; scopes
        ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanListMembersAdded",
            await self._transport.call(
                "addFanListMembers",
                {"creator_id": creator_id, "list_key": list_key},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def remove_fan_list_members(
        self,
        creator_id: str,
        list_key: _s.FanListKey,
        body: _s.FanRefsRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanListMembersRemoved:
        """Remove fans from a list — ``POST
        /partner/v1/accounts/{creatorId}/fan-lists/{listKey}/members/remove``; scopes
        ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanListMembersRemoved",
            await self._transport.call(
                "removeFanListMembers",
                {"creator_id": creator_id, "list_key": list_key},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_fans(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanPage:
        """List fans — ``GET /partner/v1/accounts/{creatorId}/fans``; scopes ``read:subscribers``."""
        return _t.cast(
            "_s.FanPage",
            await self._transport.call(
                "listFans",
                {"creator_id": creator_id},
                {"take": take, "cursor": cursor},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_fans(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.Fan]:
        """Every ``items`` item of ``list_fans``, page after page (follows ``nextCursor`` into ``cursor``)."""
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_fans(
                    creator_id,
                    take=take,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, cursor)

    async def mute_fan(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanEnvelope:
        """Mute a fan — ``PUT /partner/v1/accounts/{creatorId}/fans/{fanRef}/mute``; scopes
        ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanEnvelope",
            await self._transport.call(
                "muteFan",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def unmute_fan(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanEnvelope:
        """Unmute a fan — ``DELETE /partner/v1/accounts/{creatorId}/fans/{fanRef}/mute``; scopes
        ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanEnvelope",
            await self._transport.call(
                "unmuteFan",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def set_fan_nickname(
        self,
        creator_id: str,
        fan_ref: str,
        body: _s.FanNicknameRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanEnvelope:
        """Set a fan's nickname — ``PUT /partner/v1/accounts/{creatorId}/fans/{fanRef}/nickname``; scopes
        ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanEnvelope",
            await self._transport.call(
                "setFanNickname",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def clear_fan_nickname(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanEnvelope:
        """Remove a fan's nickname — ``DELETE /partner/v1/accounts/{creatorId}/fans/{fanRef}/nickname``;
        scopes ``write:subscribers``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanEnvelope",
            await self._transport.call(
                "clearFanNickname",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_fan_notes(
        self,
        creator_id: str,
        fan_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanNoteList:
        """List notes about a fan — ``GET /partner/v1/accounts/{creatorId}/fans/{fanRef}/notes``; scopes
        ``read:notes``.
        """
        return _t.cast(
            "_s.FanNoteList",
            await self._transport.call(
                "listFanNotes",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def create_fan_note(
        self,
        creator_id: str,
        fan_ref: str,
        body: _s.FanNoteRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanNoteEnvelope:
        """Create a note about a fan — ``POST /partner/v1/accounts/{creatorId}/fans/{fanRef}/notes``; scopes
        ``write:notes``.
        """
        return _t.cast(
            "_s.FanNoteEnvelope",
            await self._transport.call(
                "createFanNote",
                {"creator_id": creator_id, "fan_ref": fan_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def edit_fan_note(
        self,
        creator_id: str,
        fan_ref: str,
        note_ref: str,
        body: _s.FanNoteRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanNoteEnvelope:
        """Edit a note — ``PUT /partner/v1/accounts/{creatorId}/fans/{fanRef}/notes/{noteRef}``; scopes
        ``write:notes``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanNoteEnvelope",
            await self._transport.call(
                "editFanNote",
                {"creator_id": creator_id, "fan_ref": fan_ref, "note_ref": note_ref},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def delete_fan_note(
        self,
        creator_id: str,
        fan_ref: str,
        note_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Delete a note — ``DELETE /partner/v1/accounts/{creatorId}/fans/{fanRef}/notes/{noteRef}``; scopes
        ``write:notes``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "deleteFanNote",
            {"creator_id": creator_id, "fan_ref": fan_ref, "note_ref": note_ref},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def favourite_fan_note(
        self,
        creator_id: str,
        fan_ref: str,
        note_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanNoteEnvelope:
        """Mark a note as favourite — ``PUT
        /partner/v1/accounts/{creatorId}/fans/{fanRef}/notes/{noteRef}/favourite``; scopes ``write:notes``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanNoteEnvelope",
            await self._transport.call(
                "favouriteFanNote",
                {"creator_id": creator_id, "fan_ref": fan_ref, "note_ref": note_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def unfavourite_fan_note(
        self,
        creator_id: str,
        fan_ref: str,
        note_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanNoteEnvelope:
        """Remove a note from favourites — ``DELETE
        /partner/v1/accounts/{creatorId}/fans/{fanRef}/notes/{noteRef}/favourite``; scopes ``write:notes``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FanNoteEnvelope",
            await self._transport.call(
                "unfavouriteFanNote",
                {"creator_id": creator_id, "fan_ref": fan_ref, "note_ref": note_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_fan_counts(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanCounts:
        """Get fan counts — ``GET /partner/v1/accounts/{creatorId}/fans/counts``; scopes ``read:subscribers``.
        """
        return _t.cast(
            "_s.FanCounts",
            await self._transport.call(
                "getFanCounts",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_fan_presence(
        self,
        creator_id: str,
        *,
        buyer_refs: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FanPresenceResult:
        """Get fan presence — ``GET /partner/v1/accounts/{creatorId}/fans/presence``; scopes
        ``read:presence``.
        """
        return _t.cast(
            "_s.FanPresenceResult",
            await self._transport.call(
                "getFanPresence",
                {"creator_id": creator_id},
                {"buyerRefs": buyer_refs},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_top_fans(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.TopFanList:
        """List top fans — ``GET /partner/v1/accounts/{creatorId}/fans/top``; scopes
        ``read:subscribers:spend``.
        """
        return _t.cast(
            "_s.TopFanList",
            await self._transport.call(
                "listTopFans",
                {"creator_id": creator_id},
                {"limit": limit},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_subscribers(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SubscriberPage:
        """List active subscribers — ``GET /partner/v1/accounts/{creatorId}/subscribers``; scopes
        ``read:subscribers``.
        """
        return _t.cast(
            "_s.SubscriberPage",
            await self._transport.call(
                "listSubscribers",
                {"creator_id": creator_id},
                {"skip": skip, "take": take},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_subscribers(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        skip: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncOffsetPaginator[_s.Subscriber]:
        """Every ``items`` item of ``list_subscribers``, page after page (``skip`` advances by the items
        received).
        """
        async def fetch(page_skip: int | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_subscribers(
                    creator_id,
                    take=take,
                    skip=page_skip,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
            )

        return AsyncOffsetPaginator(fetch, skip, take)

    # ── Media ──────────────────────────────────────────────────────────────────────────────────────────────

    async def list_media_assets(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        library: _t.Literal["public", "private"] | None = None,
        kind: _s.MediaKind | None = None,
        tag_id: str | None = None,
        album_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAssetPage | _s.VaultPage:
        """List media assets — ``GET /partner/v1/accounts/{creatorId}/media/assets``; scopes ``read:media``.
        """
        return _t.cast(
            "_s.MediaAssetPage | _s.VaultPage",
            await self._transport.call(
                "listMediaAssets",
                {"creator_id": creator_id},
                {
                    "skip": skip,
                    "take": take,
                    "library": library,
                    "kind": kind,
                    "tagId": tag_id,
                    "albumId": album_id,
                },
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_media_assets(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        library: _t.Literal["public", "private"] | None = None,
        kind: _s.MediaKind | None = None,
        tag_id: str | None = None,
        album_id: str | None = None,
        skip: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncOffsetPaginator[_s.VaultAsset]:
        """Every ``items`` item of ``list_media_assets``, page after page (``skip`` advances by the items
        received).
        """
        async def fetch(page_skip: int | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_media_assets(
                    creator_id,
                    take=take,
                    library=library,
                    kind=kind,
                    tag_id=tag_id,
                    album_id=album_id,
                    skip=page_skip,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
            )

        return AsyncOffsetPaginator(fetch, skip, take)

    async def delete_media_asset(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AssetDeleted:
        """Delete a media asset — ``DELETE /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}``;
        scopes ``delete:media``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AssetDeleted",
            await self._transport.call(
                "deleteMediaAsset",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def archive_media_asset(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AssetLifecycleResult:
        """Archive a media asset — ``POST
        /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/archive``; scopes ``write:media``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.AssetLifecycleResult",
            await self._transport.call(
                "archiveMediaAsset",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def fetch_media_asset_bytes(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        grant: str,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> bytes:
        """Download a media rendition — ``GET
        /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/bytes``; scopes ``read:media``.
        """
        return await self._transport.call_bytes(
            "fetchMediaAssetBytes",
            {"creator_id": creator_id, "media_asset_id": media_asset_id},
            {"grant": grant},
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def create_media_fetch_grant(
        self,
        creator_id: str,
        media_asset_id: str,
        body: _s.CreateMediaFetchGrantRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaFetchGrant:
        """Create a media fetch grant — ``POST
        /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/fetch-grant``; scopes ``read:media``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaFetchGrant",
            await self._transport.call(
                "createMediaFetchGrant",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def restore_media_asset(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AssetLifecycleResult:
        """Restore a media asset — ``POST
        /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/restore``; scopes ``write:media``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.AssetLifecycleResult",
            await self._transport.call(
                "restoreMediaAsset",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def create_upload_session(
        self,
        creator_id: str,
        body: _s.CreateUploadRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.UploadSessionCreated:
        """Create an upload session — ``POST /partner/v1/accounts/{creatorId}/media/uploads``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.UploadSessionCreated",
            await self._transport.call(
                "createUploadSession",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def abort_upload_session(
        self,
        creator_id: str,
        upload_session_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Cancel an upload session — ``POST
        /partner/v1/accounts/{creatorId}/media/uploads/{uploadSessionId}/abort``; scopes ``write:media``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "abortUploadSession",
            {"creator_id": creator_id, "upload_session_id": upload_session_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def finalize_upload_session(
        self,
        creator_id: str,
        upload_session_id: str,
        *,
        body: _s.FinalizeUploadRequest | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.FinalizedUpload:
        """Complete an upload session — ``POST
        /partner/v1/accounts/{creatorId}/media/uploads/{uploadSessionId}/finalize``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.FinalizedUpload",
            await self._transport.call(
                "finalizeUploadSession",
                {"creator_id": creator_id, "upload_session_id": upload_session_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def sign_upload_parts(
        self,
        creator_id: str,
        upload_session_id: str,
        body: _s.SignUploadPartsRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SignedUploadParts:
        """Generate upload part URLs — ``POST
        /partner/v1/accounts/{creatorId}/media/uploads/{uploadSessionId}/parts``; scopes ``write:media``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.SignedUploadParts",
            await self._transport.call(
                "signUploadParts",
                {"creator_id": creator_id, "upload_session_id": upload_session_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Media vault ────────────────────────────────────────────────────────────────────────────────────────

    async def get_media_asset(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAssetDetail:
        """Get a media asset — ``GET /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}``; scopes
        ``read:media``.
        """
        return _t.cast(
            "_s.MediaAssetDetail",
            await self._transport.call(
                "getMediaAsset",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_media_albums(
        self,
        creator_id: str,
        *,
        q: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        archived: _t.Literal["true", "false"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbumPage:
        """List albums — ``GET /partner/v1/accounts/{creatorId}/media/albums``; scopes ``read:media``."""
        return _t.cast(
            "_s.MediaAlbumPage",
            await self._transport.call(
                "listMediaAlbums",
                {"creator_id": creator_id},
                {"q": q, "limit": limit, "cursor": cursor, "archived": archived},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_media_albums(
        self,
        creator_id: str,
        *,
        q: str | None = None,
        limit: int | None = None,
        archived: _t.Literal["true", "false"] | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.MediaAlbum]:
        """Every ``items`` item of ``list_media_albums``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_media_albums(
                    creator_id,
                    q=q,
                    limit=limit,
                    archived=archived,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, cursor)

    async def create_media_album(
        self,
        creator_id: str,
        body: _s.CreateMediaAlbumRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbum:
        """Create an album — ``POST /partner/v1/accounts/{creatorId}/media/albums``; scopes ``write:media``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaAlbum",
            await self._transport.call(
                "createMediaAlbum",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_media_album(
        self,
        creator_id: str,
        album_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbum:
        """Get an album — ``GET /partner/v1/accounts/{creatorId}/media/albums/{albumId}``; scopes
        ``read:media``.
        """
        return _t.cast(
            "_s.MediaAlbum",
            await self._transport.call(
                "getMediaAlbum",
                {"creator_id": creator_id, "album_id": album_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def update_media_album(
        self,
        creator_id: str,
        album_id: str,
        body: _s.UpdateMediaAlbumRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbum:
        """Update an album — ``PATCH /partner/v1/accounts/{creatorId}/media/albums/{albumId}``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaAlbum",
            await self._transport.call(
                "updateMediaAlbum",
                {"creator_id": creator_id, "album_id": album_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def delete_media_album(
        self,
        creator_id: str,
        album_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Delete an album — ``DELETE /partner/v1/accounts/{creatorId}/media/albums/{albumId}``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "deleteMediaAlbum",
            {"creator_id": creator_id, "album_id": album_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def archive_media_album(
        self,
        creator_id: str,
        album_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbumLifecycle:
        """Archive an album — ``POST /partner/v1/accounts/{creatorId}/media/albums/{albumId}/archive``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaAlbumLifecycle",
            await self._transport.call(
                "archiveMediaAlbum",
                {"creator_id": creator_id, "album_id": album_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_media_album_assets(
        self,
        creator_id: str,
        album_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbumAssetPage:
        """List an album's assets — ``GET /partner/v1/accounts/{creatorId}/media/albums/{albumId}/assets``;
        scopes ``read:media``.
        """
        return _t.cast(
            "_s.MediaAlbumAssetPage",
            await self._transport.call(
                "listMediaAlbumAssets",
                {"creator_id": creator_id, "album_id": album_id},
                {"limit": limit, "cursor": cursor},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_media_album_assets(
        self,
        creator_id: str,
        album_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[dict[str, _t.Any]]:
        """Every ``items`` item of ``list_media_album_assets``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_media_album_assets(
                    creator_id,
                    album_id,
                    limit=limit,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, cursor)

    async def add_media_album_asset(
        self,
        creator_id: str,
        album_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbumMembership:
        """Add an asset to an album — ``PUT
        /partner/v1/accounts/{creatorId}/media/albums/{albumId}/assets/{mediaAssetId}``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaAlbumMembership",
            await self._transport.call(
                "addMediaAlbumAsset",
                {"creator_id": creator_id, "album_id": album_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def remove_media_album_asset(
        self,
        creator_id: str,
        album_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Remove an asset from an album — ``DELETE
        /partner/v1/accounts/{creatorId}/media/albums/{albumId}/assets/{mediaAssetId}``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "removeMediaAlbumAsset",
            {"creator_id": creator_id, "album_id": album_id, "media_asset_id": media_asset_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def restore_media_album(
        self,
        creator_id: str,
        album_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAlbumLifecycle:
        """Restore an album — ``POST /partner/v1/accounts/{creatorId}/media/albums/{albumId}/restore``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaAlbumLifecycle",
            await self._transport.call(
                "restoreMediaAlbum",
                {"creator_id": creator_id, "album_id": album_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def set_media_asset_asking_price(
        self,
        creator_id: str,
        media_asset_id: str,
        body: _s.MediaAssetAskingPriceRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAssetAskingPrice:
        """Set an asset's asking price — ``PUT
        /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/asking-price``; scopes
        ``write:media``, ``money:media``; needs action approval: may raise ``ApprovalRequiredError`` —
        re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MediaAssetAskingPrice",
            await self._transport.call(
                "setMediaAssetAskingPrice",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_media_asset_maturity(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAssetMaturity:
        """Get an asset's maturity — ``GET
        /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/maturity``; scopes ``read:media``.
        """
        return _t.cast(
            "_s.MediaAssetMaturity",
            await self._transport.call(
                "getMediaAssetMaturity",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_media_asset_tags(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaTagItems:
        """List an asset's tags — ``GET /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/tags``;
        scopes ``read:media``.
        """
        return _t.cast(
            "_s.MediaTagItems",
            await self._transport.call(
                "listMediaAssetTags",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def assign_media_asset_tag(
        self,
        creator_id: str,
        media_asset_id: str,
        tag_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaTagAssignment:
        """Tag an asset — ``PUT /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/tags/{tagId}``;
        scopes ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaTagAssignment",
            await self._transport.call(
                "assignMediaAssetTag",
                {"creator_id": creator_id, "media_asset_id": media_asset_id, "tag_id": tag_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def unassign_media_asset_tag(
        self,
        creator_id: str,
        media_asset_id: str,
        tag_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Remove a tag from an asset — ``DELETE
        /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/tags/{tagId}``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "unassignMediaAssetTag",
            {"creator_id": creator_id, "media_asset_id": media_asset_id, "tag_id": tag_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def list_media_asset_usage(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        kind: _t.Literal["content", "direct_message", "order_delivery"],
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAssetUsagePage:
        """List an asset's usage — ``GET /partner/v1/accounts/{creatorId}/media/assets/{mediaAssetId}/usage``;
        scopes ``read:media``.
        """
        return _t.cast(
            "_s.MediaAssetUsagePage",
            await self._transport.call(
                "listMediaAssetUsage",
                {"creator_id": creator_id, "media_asset_id": media_asset_id},
                {"kind": kind, "limit": limit, "cursor": cursor},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_media_asset_usage(
        self,
        creator_id: str,
        media_asset_id: str,
        *,
        kind: _t.Literal["content", "direct_message", "order_delivery"],
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[dict[str, _t.Any]]:
        """Every ``items`` item of ``list_media_asset_usage``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_media_asset_usage(
                    creator_id,
                    media_asset_id,
                    kind=kind,
                    limit=limit,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, cursor)

    async def get_media_asset_statuses(
        self,
        creator_id: str,
        *,
        ids: str,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaAssetStatuses:
        """Get media asset statuses — ``GET /partner/v1/accounts/{creatorId}/media/assets/status``; scopes
        ``read:media``.
        """
        return _t.cast(
            "_s.MediaAssetStatuses",
            await self._transport.call(
                "getMediaAssetStatuses",
                {"creator_id": creator_id},
                {"ids": ids},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_media_storage(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaStorage:
        """Get vault storage — ``GET /partner/v1/accounts/{creatorId}/media/storage``; scopes ``read:media``.
        """
        return _t.cast(
            "_s.MediaStorage",
            await self._transport.call(
                "getMediaStorage",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_media_tags(
        self,
        creator_id: str,
        *,
        q: str | None = None,
        limit: int | None = None,
        cursor: str | None = None,
        archived: _t.Literal["true", "false"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaTagPage:
        """List tags — ``GET /partner/v1/accounts/{creatorId}/media/tags``; scopes ``read:media``."""
        return _t.cast(
            "_s.MediaTagPage",
            await self._transport.call(
                "listMediaTags",
                {"creator_id": creator_id},
                {"q": q, "limit": limit, "cursor": cursor, "archived": archived},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_media_tags(
        self,
        creator_id: str,
        *,
        q: str | None = None,
        limit: int | None = None,
        archived: _t.Literal["true", "false"] | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.MediaTag]:
        """Every ``items`` item of ``list_media_tags``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_media_tags(
                    creator_id,
                    q=q,
                    limit=limit,
                    archived=archived,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, cursor)

    async def create_media_tag(
        self,
        creator_id: str,
        body: _s.MediaTagNameRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaTag:
        """Create a tag — ``POST /partner/v1/accounts/{creatorId}/media/tags``; scopes ``write:media``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaTag",
            await self._transport.call(
                "createMediaTag",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def rename_media_tag(
        self,
        creator_id: str,
        tag_id: str,
        body: _s.MediaTagNameRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MediaTag:
        """Rename a tag — ``PATCH /partner/v1/accounts/{creatorId}/media/tags/{tagId}``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MediaTag",
            await self._transport.call(
                "renameMediaTag",
                {"creator_id": creator_id, "tag_id": tag_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def delete_media_tag(
        self,
        creator_id: str,
        tag_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Delete a tag — ``DELETE /partner/v1/accounts/{creatorId}/media/tags/{tagId}``; scopes
        ``write:media``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "deleteMediaTag",
            {"creator_id": creator_id, "tag_id": tag_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    # ── Content ────────────────────────────────────────────────────────────────────────────────────────────

    async def delete_own_content_comment(
        self,
        creator_id: str,
        comment_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.DeleteOwnContentCommentResponse:
        """Withdraw the creator's own comment — ``DELETE
        /partner/v1/accounts/{creatorId}/comments/{commentId}``; scopes ``write:content``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.DeleteOwnContentCommentResponse",
            await self._transport.call(
                "deleteOwnContentComment",
                {"creator_id": creator_id, "comment_id": comment_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_content(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        status: _s.ContentStatus | None = None,
        scheduled: _t.Literal["true"] | None = None,
        review: _s.ListContentReview | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ContentPage:
        """List content items — ``GET /partner/v1/accounts/{creatorId}/content``; scopes ``read:content``."""
        return _t.cast(
            "_s.ContentPage",
            await self._transport.call(
                "listContent",
                {"creator_id": creator_id},
                {"skip": skip, "take": take, "status": status, "scheduled": scheduled, "review": review},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_content(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        status: _s.ContentStatus | None = None,
        scheduled: _t.Literal["true"] | None = None,
        review: _s.ListContentReview | None = None,
        skip: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncOffsetPaginator[_s.ContentPageItemsItem]:
        """Every ``items`` item of ``list_content``, page after page (``skip`` advances by the items
        received).
        """
        async def fetch(page_skip: int | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_content(
                    creator_id,
                    take=take,
                    status=status,
                    scheduled=scheduled,
                    review=review,
                    skip=page_skip,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
            )

        return AsyncOffsetPaginator(fetch, skip, take)

    async def create_content(
        self,
        creator_id: str,
        body: _s.CreateContentRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ContentCreated:
        """Create a content item — ``POST /partner/v1/accounts/{creatorId}/content``; scopes
        ``write:content``; needs action approval when it sets ``priceCents``, ``isGated``, ``currency``:
        may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.ContentCreated",
            await self._transport.call(
                "createContent",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_content(
        self,
        creator_id: str,
        content_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ContentItemEnvelope:
        """Get a content item — ``GET /partner/v1/accounts/{creatorId}/content/{contentId}``; scopes
        ``read:content``.
        """
        return _t.cast(
            "_s.ContentItemEnvelope",
            await self._transport.call(
                "getContent",
                {"creator_id": creator_id, "content_id": content_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def update_content(
        self,
        creator_id: str,
        content_id: str,
        body: _s.UpdateContentRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ContentItemEnvelope:
        """Update a content item — ``PATCH /partner/v1/accounts/{creatorId}/content/{contentId}``; scopes
        ``write:content``; needs action approval when it sets ``priceCents``, ``currency``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.ContentItemEnvelope",
            await self._transport.call(
                "updateContent",
                {"creator_id": creator_id, "content_id": content_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def delete_content(
        self,
        creator_id: str,
        content_id: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.DeleteContentResponse:
        """Delete a content item — ``DELETE /partner/v1/accounts/{creatorId}/content/{contentId}``; scopes
        ``delete:content``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.DeleteContentResponse",
            await self._transport.call(
                "deleteContent",
                {"creator_id": creator_id, "content_id": content_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def list_content_attachments(
        self,
        creator_id: str,
        content_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ListContentAttachmentsResponse:
        """List a content item's attachments — ``GET
        /partner/v1/accounts/{creatorId}/content/{contentId}/attachments``; scopes ``read:content``.
        """
        return _t.cast(
            "_s.ListContentAttachmentsResponse",
            await self._transport.call(
                "listContentAttachments",
                {"creator_id": creator_id, "content_id": content_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def attach_content_media(
        self,
        creator_id: str,
        content_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ContentAttachmentEnvelope:
        """Attach a vault asset — ``PUT
        /partner/v1/accounts/{creatorId}/content/{contentId}/attachments/{mediaAssetId}``; scopes
        ``write:content``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ContentAttachmentEnvelope",
            await self._transport.call(
                "attachContentMedia",
                {"creator_id": creator_id, "content_id": content_id, "media_asset_id": media_asset_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def detach_content_media(
        self,
        creator_id: str,
        content_id: str,
        media_asset_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Detach a vault asset — ``DELETE
        /partner/v1/accounts/{creatorId}/content/{contentId}/attachments/{mediaAssetId}``; scopes
        ``write:content``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "detachContentMedia",
            {"creator_id": creator_id, "content_id": content_id, "media_asset_id": media_asset_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def reorder_content_attachments(
        self,
        creator_id: str,
        content_id: str,
        body: _s.ReorderContentAttachmentsRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ReorderContentAttachmentsResponse:
        """Reorder a content item's attachments — ``PUT
        /partner/v1/accounts/{creatorId}/content/{contentId}/attachments/order``; scopes ``write:content``;
        no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ReorderContentAttachmentsResponse",
            await self._transport.call(
                "reorderContentAttachments",
                {"creator_id": creator_id, "content_id": content_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_content_comments(
        self,
        creator_id: str,
        content_id: str,
        *,
        page_size: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ListContentCommentsResponse:
        """List comments on a post — ``GET /partner/v1/accounts/{creatorId}/content/{contentId}/comments``;
        scopes ``read:content``.
        """
        return _t.cast(
            "_s.ListContentCommentsResponse",
            await self._transport.call(
                "listContentComments",
                {"creator_id": creator_id, "content_id": content_id},
                {"pageSize": page_size, "cursor": cursor},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_content_comments(
        self,
        creator_id: str,
        content_id: str,
        *,
        page_size: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.ContentComment]:
        """Every ``items`` item of ``list_content_comments``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_content_comments(
                    creator_id,
                    content_id,
                    page_size=page_size,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, cursor)

    async def reply_to_content_comment(
        self,
        creator_id: str,
        content_id: str,
        body: _s.ReplyToContentCommentRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ContentCommentWritten:
        """Create a comment as the creator — ``POST
        /partner/v1/accounts/{creatorId}/content/{contentId}/comments``; scopes ``write:content``.
        """
        return _t.cast(
            "_s.ContentCommentWritten",
            await self._transport.call(
                "replyToContentComment",
                {"creator_id": creator_id, "content_id": content_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def remove_content_comment(
        self,
        creator_id: str,
        content_id: str,
        comment_id: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.RemoveContentCommentResponse:
        """Remove a comment from a post — ``DELETE
        /partner/v1/accounts/{creatorId}/content/{contentId}/comments/{commentId}``; scopes
        ``delete:comments``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.RemoveContentCommentResponse",
            await self._transport.call(
                "removeContentComment",
                {"creator_id": creator_id, "content_id": content_id, "comment_id": comment_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def schedule_content(
        self,
        creator_id: str,
        content_id: str,
        body: _s.ScheduleContentRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ScheduleContentResponse:
        """Schedule or reschedule a draft — ``PUT
        /partner/v1/accounts/{creatorId}/content/{contentId}/schedule``; scopes ``write:content``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ScheduleContentResponse",
            await self._transport.call(
                "scheduleContent",
                {"creator_id": creator_id, "content_id": content_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def unschedule_content(
        self,
        creator_id: str,
        content_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> None:
        """Cancel a draft's schedule — ``DELETE
        /partner/v1/accounts/{creatorId}/content/{contentId}/schedule``; scopes ``write:content``; no
        Idempotency-Key in the spec: attempted once, never retried.
        """
        await self._transport.call(
            "unscheduleContent",
            {"creator_id": creator_id, "content_id": content_id},
            None,
            None,
            CallOptions(request_id=request_id, timeout=timeout, headers=headers),
        )

    async def get_account_profile(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ProfileEnvelope:
        """Get the creator's profile — ``GET /partner/v1/accounts/{creatorId}/profile``; scopes
        ``read:profile``.
        """
        return _t.cast(
            "_s.ProfileEnvelope",
            await self._transport.call(
                "getAccountProfile",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def update_account_profile(
        self,
        creator_id: str,
        body: _s.UpdateProfileRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.ProfileEnvelope:
        """Update the creator's profile — ``PATCH /partner/v1/accounts/{creatorId}/profile``; scopes
        ``write:profile``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.ProfileEnvelope",
            await self._transport.call(
                "updateAccountProfile",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_storefront(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get the storefront — ``GET /partner/v1/accounts/{creatorId}/storefront``; scopes ``read:profile``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            await self._transport.call(
                "getStorefront",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def update_storefront(
        self,
        creator_id: str,
        body: dict[str, _t.Any],
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Update the storefront — ``PATCH /partner/v1/accounts/{creatorId}/storefront``; scopes
        ``write:profile``; needs action approval when it sets ``defaultAmountCents``,
        ``suggestedAmountsCents``, ``minAmountCents``, ``maxAmountCents``, ``currency``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            await self._transport.call(
                "updateStorefront",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def rotate_storefront_link(
        self,
        creator_id: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Rotate the storefront link — ``POST /partner/v1/accounts/{creatorId}/storefront/rotate-link``;
        scopes ``delete:storefront_link``; needs action approval: may raise ``ApprovalRequiredError`` —
        re-send with ``approval_id=``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            await self._transport.call(
                "rotateStorefrontLink",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_subscription_plan(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get subscription plan — ``GET /partner/v1/accounts/{creatorId}/subscription-plan``; scopes
        ``read:profile``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            await self._transport.call(
                "getSubscriptionPlan",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def create_subscription_plan_version(
        self,
        creator_id: str,
        body: _s.CreateSubscriptionPlanVersionRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Create a subscription price version — ``POST
        /partner/v1/accounts/{creatorId}/subscription-plan/versions``; scopes ``money:subscription``; needs
        action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            await self._transport.call(
                "createSubscriptionPlanVersion",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    # ── Analytics ──────────────────────────────────────────────────────────────────────────────────────────

    async def get_account_health(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get account health — ``GET /partner/v1/accounts/{creatorId}/account-health``; scopes
        ``read:analytics``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            await self._transport.call(
                "getAccountHealth",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_earnings_goal(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get the earnings goal — ``GET /partner/v1/accounts/{creatorId}/earnings-goal``; scopes
        ``read:revenue``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            await self._transport.call(
                "getEarningsGoal",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def set_earnings_goal(
        self,
        creator_id: str,
        body: _s.SetEarningsGoalRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Set the earnings goal — ``PUT /partner/v1/accounts/{creatorId}/earnings-goal``; scopes
        ``write:goals``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            await self._transport.call(
                "setEarningsGoal",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def reset_earnings_goal(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Remove the earnings goal — ``DELETE /partner/v1/accounts/{creatorId}/earnings-goal``; scopes
        ``write:goals``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            await self._transport.call(
                "resetEarningsGoal",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_economics_terms(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get economics terms — ``GET /partner/v1/accounts/{creatorId}/economics-terms``; scopes
        ``read:revenue``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            await self._transport.call(
                "getEconomicsTerms",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_insights(
        self,
        creator_id: str,
        *,
        range: _t.Literal["7d", "30d", "90d", "all"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get earnings insights — ``GET /partner/v1/accounts/{creatorId}/insights``; scopes ``read:revenue``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            await self._transport.call(
                "getInsights",
                {"creator_id": creator_id},
                {"range": range},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_insights_feed(
        self,
        creator_id: str,
        *,
        range: _t.Literal["7d", "30d", "90d", "all"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get feed impressions — ``GET /partner/v1/accounts/{creatorId}/insights/feed``; scopes
        ``read:analytics``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            await self._transport.call(
                "listInsightsFeed",
                {"creator_id": creator_id},
                {"range": range},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_sales_summary(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get the sales summary — ``GET /partner/v1/accounts/{creatorId}/sales-summary``; scopes
        ``read:revenue``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            await self._transport.call(
                "getSalesSummary",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_subscriber_count(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> dict[str, _t.Any]:
        """Get the subscriber count — ``GET /partner/v1/accounts/{creatorId}/subscriber-count``; scopes
        ``read:analytics``.
        """
        return _t.cast(
            "dict[str, _t.Any]",
            await self._transport.call(
                "getSubscriberCount",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Links ──────────────────────────────────────────────────────────────────────────────────────────────

    async def list_marketing_links(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        before: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketingLinkPage:
        """List marketing links — ``GET /partner/v1/accounts/{creatorId}/links``; scopes ``read:links``."""
        return _t.cast(
            "_s.MarketingLinkPage",
            await self._transport.call(
                "listMarketingLinks",
                {"creator_id": creator_id},
                {"limit": limit, "before": before},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def create_marketing_link(
        self,
        creator_id: str,
        body: _s.CreateMarketingLinkRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketingLinkEnvelope:
        """Create a marketing link — ``POST /partner/v1/accounts/{creatorId}/links``; scopes ``write:links``.
        """
        return _t.cast(
            "_s.MarketingLinkEnvelope",
            await self._transport.call(
                "createMarketingLink",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_marketing_link(
        self,
        creator_id: str,
        ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketingLinkEnvelope:
        """Get a marketing link — ``GET /partner/v1/accounts/{creatorId}/links/{ref}``; scopes ``read:links``.
        """
        return _t.cast(
            "_s.MarketingLinkEnvelope",
            await self._transport.call(
                "getMarketingLink",
                {"creator_id": creator_id, "ref": ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def update_marketing_link(
        self,
        creator_id: str,
        ref: str,
        body: _s.UpdateMarketingLinkRequest,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketingLinkEnvelope:
        """Update a marketing link — ``PATCH /partner/v1/accounts/{creatorId}/links/{ref}``; scopes
        ``write:links``; no Idempotency-Key in the spec: attempted once, never retried.
        """
        return _t.cast(
            "_s.MarketingLinkEnvelope",
            await self._transport.call(
                "updateMarketingLink",
                {"creator_id": creator_id, "ref": ref},
                None,
                body,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Orders ─────────────────────────────────────────────────────────────────────────────────────────────

    async def list_creator_order_conversations(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.OrderConversationPage:
        """List order conversations — ``GET /partner/v1/accounts/{creatorId}/order-conversations``; scopes
        ``read:orders``.
        """
        return _t.cast(
            "_s.OrderConversationPage",
            await self._transport.call(
                "listCreatorOrderConversations",
                {"creator_id": creator_id},
                {"skip": skip, "take": take},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_creator_order_conversations(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        skip: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncOffsetPaginator[_s.OrderConversationRow]:
        """Every ``items`` item of ``list_creator_order_conversations``, page after page (``skip`` advances by
        the items received).
        """
        async def fetch(page_skip: int | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_creator_order_conversations(
                    creator_id,
                    take=take,
                    skip=page_skip,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
            )

        return AsyncOffsetPaginator(fetch, skip, take)

    async def mark_creator_order_conversation_read(
        self,
        creator_id: str,
        conversation_id: str,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.OkResult:
        """Mark an order conversation read — ``POST
        /partner/v1/accounts/{creatorId}/order-conversations/{conversationId}/read``; scopes
        ``write:orders``.
        """
        return _t.cast(
            "_s.OkResult",
            await self._transport.call(
                "markCreatorOrderConversationRead",
                {"creator_id": creator_id, "conversation_id": conversation_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def list_creator_order_counterparts(
        self,
        creator_id: str,
        *,
        orders: str,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.OrderCounterparts:
        """List the buyers in order conversations — ``GET
        /partner/v1/accounts/{creatorId}/order-conversations/counterparts``; scopes ``read:orders``.
        """
        return _t.cast(
            "_s.OrderCounterparts",
            await self._transport.call(
                "listCreatorOrderCounterparts",
                {"creator_id": creator_id},
                {"orders": orders},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_creator_orders(
        self,
        creator_id: str,
        *,
        skip: int | None = None,
        take: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SellerOrderPage:
        """List orders — ``GET /partner/v1/accounts/{creatorId}/orders``; scopes ``read:orders``."""
        return _t.cast(
            "_s.SellerOrderPage",
            await self._transport.call(
                "listCreatorOrders",
                {"creator_id": creator_id},
                {"skip": skip, "take": take},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_creator_orders(
        self,
        creator_id: str,
        *,
        take: int | None = None,
        skip: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncOffsetPaginator[_s.SellerOrderRow]:
        """Every ``orders`` item of ``list_creator_orders``, page after page (``skip`` advances by the items
        received).
        """
        async def fetch(page_skip: int | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_creator_orders(
                    creator_id,
                    take=take,
                    skip=page_skip,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "orders",
            )

        return AsyncOffsetPaginator(fetch, skip, take)

    async def get_creator_order(
        self,
        creator_id: str,
        order_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.SellerOrder:
        """Get an order — ``GET /partner/v1/accounts/{creatorId}/orders/{orderId}``; scopes ``read:orders``.
        """
        return _t.cast(
            "_s.SellerOrder",
            await self._transport.call(
                "getCreatorOrder",
                {"creator_id": creator_id, "order_id": order_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def acknowledge_creator_order(
        self,
        creator_id: str,
        order_id: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AcknowledgedResult:
        """Acknowledge an order — ``POST /partner/v1/accounts/{creatorId}/orders/{orderId}/acknowledgement``;
        scopes ``write:orders:fulfilment``; needs action approval: may raise ``ApprovalRequiredError`` —
        re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AcknowledgedResult",
            await self._transport.call(
                "acknowledgeCreatorOrder",
                {"creator_id": creator_id, "order_id": order_id},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_creator_order_claims(
        self,
        creator_id: str,
        order_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.OrderClaimsView:
        """Get an order's claims — ``GET /partner/v1/accounts/{creatorId}/orders/{orderId}/claims``; scopes
        ``read:orders``.
        """
        return _t.cast(
            "_s.OrderClaimsView",
            await self._transport.call(
                "getCreatorOrderClaims",
                {"creator_id": creator_id, "order_id": order_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def respond_to_creator_order_claim(
        self,
        creator_id: str,
        order_id: str,
        claim_ref: str,
        body: _s.ClaimResponseRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.RecordedResult:
        """Reply to a buyer's claim — ``POST
        /partner/v1/accounts/{creatorId}/orders/{orderId}/claims/{claimRef}/response``; scopes
        ``write:orders``.
        """
        return _t.cast(
            "_s.RecordedResult",
            await self._transport.call(
                "respondToCreatorOrderClaim",
                {"creator_id": creator_id, "order_id": order_id, "claim_ref": claim_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def deliver_creator_order(
        self,
        creator_id: str,
        order_id: str,
        *,
        body: _s.DeliveryRequest | None = None,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.DeliveryResult:
        """Deliver an order — ``POST /partner/v1/accounts/{creatorId}/orders/{orderId}/delivery``; scopes
        ``write:orders``.
        """
        return _t.cast(
            "_s.DeliveryResult",
            await self._transport.call(
                "deliverCreatorOrder",
                {"creator_id": creator_id, "order_id": order_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_creator_order_thread(
        self,
        creator_id: str,
        order_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.PartnerOrderThread:
        """Get an order's conversation — ``GET /partner/v1/accounts/{creatorId}/orders/{orderId}/messages``;
        scopes ``read:orders``.
        """
        return _t.cast(
            "_s.PartnerOrderThread",
            await self._transport.call(
                "getCreatorOrderThread",
                {"creator_id": creator_id, "order_id": order_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def send_creator_order_message(
        self,
        creator_id: str,
        order_id: str,
        body: _s.PartnerOrderMessageRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.PartnerOrderMessageEnvelope:
        """Send an order message — ``POST /partner/v1/accounts/{creatorId}/orders/{orderId}/messages``; scopes
        ``write:orders``.
        """
        return _t.cast(
            "_s.PartnerOrderMessageEnvelope",
            await self._transport.call(
                "sendCreatorOrderMessage",
                {"creator_id": creator_id, "order_id": order_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def list_creator_refund_requests(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.RefundRequestQueue:
        """List refund requests — ``GET /partner/v1/accounts/{creatorId}/refund-requests``; scopes
        ``read:orders``.
        """
        return _t.cast(
            "_s.RefundRequestQueue",
            await self._transport.call(
                "listCreatorRefundRequests",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── Marketplace ────────────────────────────────────────────────────────────────────────────────────────

    async def list_marketplace_deals(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDealPage:
        """List deals — ``GET /partner/v1/accounts/{creatorId}/marketplace/deals``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDealPage",
            await self._transport.call(
                "listMarketplaceDeals",
                {"creator_id": creator_id},
                {"limit": limit, "cursor": cursor},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_marketplace_deals(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.MarketplaceDeal]:
        """Every ``items`` item of ``list_marketplace_deals``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_marketplace_deals(
                    creator_id,
                    limit=limit,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, cursor)

    async def record_marketplace_deal(
        self,
        creator_id: str,
        body: _s.RecordMarketplaceDealRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Record a deal — ``POST /partner/v1/accounts/{creatorId}/marketplace/deals``; scopes
        ``money:marketplace``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "recordMarketplaceDeal",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_marketplace_deal(
        self,
        creator_id: str,
        deal_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDeal:
        """Get a deal — ``GET /partner/v1/accounts/{creatorId}/marketplace/deals/{dealRef}``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDeal",
            await self._transport.call(
                "getMarketplaceDeal",
                {"creator_id": creator_id, "deal_ref": deal_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_marketplace_deal_order(
        self,
        creator_id: str,
        deal_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Get a deal's order — ``GET /partner/v1/accounts/{creatorId}/marketplace/deals/{dealRef}/order``;
        scopes ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "getMarketplaceDealOrder",
                {"creator_id": creator_id, "deal_ref": deal_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_marketplace_listings(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        state: _t.Literal["DRAFT", "PUBLISHED", "PAUSED", "ARCHIVED"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListingPage:
        """List listings — ``GET /partner/v1/accounts/{creatorId}/marketplace/listings``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceListingPage",
            await self._transport.call(
                "listMarketplaceListings",
                {"creator_id": creator_id},
                {"limit": limit, "cursor": cursor, "state": state},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_marketplace_listings(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        state: _t.Literal["DRAFT", "PUBLISHED", "PAUSED", "ARCHIVED"] | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.MarketplaceListing]:
        """Every ``items`` item of ``list_marketplace_listings``, page after page (follows ``nextCursor`` into
        ``cursor``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_marketplace_listings(
                    creator_id,
                    limit=limit,
                    state=state,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, cursor)

    async def create_marketplace_listing(
        self,
        creator_id: str,
        body: _s.CreateMarketplaceListingRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Create a listing — ``POST /partner/v1/accounts/{creatorId}/marketplace/listings``; scopes
        ``money:marketplace``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            await self._transport.call(
                "createMarketplaceListing",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_marketplace_listing(
        self,
        creator_id: str,
        listing_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Get a listing — ``GET /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            await self._transport.call(
                "getMarketplaceListing",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def archive_marketplace_listing(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.MarketplaceVersionRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Archive a listing — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/archive``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            await self._transport.call(
                "archiveMarketplaceListing",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def set_marketplace_listing_cover(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.SetMarketplaceListingCoverRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Set a listing's cover image — ``PUT
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/cover``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            await self._transport.call(
                "setMarketplaceListingCover",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_marketplace_listing_offer(
        self,
        creator_id: str,
        listing_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Get a listing's tiers and add-ons — ``GET
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/offer``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "getMarketplaceListingOffer",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def replace_marketplace_listing_offer(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.ReplaceMarketplaceListingOfferRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Replace a listing's tiers and add-ons — ``PUT
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/offer``; scopes
        ``write:marketplace``; needs action approval when it sets ``packages[].price``, ``addons[].price``:
        may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "replaceMarketplaceListingOffer",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def pause_marketplace_listing(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.MarketplaceVersionRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Pause a listing — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/pause``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            await self._transport.call(
                "pauseMarketplaceListing",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def update_marketplace_listing_presentation(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.UpdateMarketplaceListingPresentationRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Replace a listing's presentation — ``PATCH
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/presentation``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            await self._transport.call(
                "updateMarketplaceListingPresentation",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def publish_marketplace_listing(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.MarketplaceVersionRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Publish a listing — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/publish``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            await self._transport.call(
                "publishMarketplaceListing",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_marketplace_listing_samples(
        self,
        creator_id: str,
        listing_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Get a listing's samples — ``GET
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/samples``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "getMarketplaceListingSamples",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def replace_marketplace_listing_samples(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.ReplaceMarketplaceListingSamplesRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Replace a listing's samples — ``PUT
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/samples``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "replaceMarketplaceListingSamples",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def update_marketplace_listing_terms(
        self,
        creator_id: str,
        listing_ref: str,
        body: _s.UpdateMarketplaceListingTermsRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceListing:
        """Replace a listing's terms — ``PATCH
        /partner/v1/accounts/{creatorId}/marketplace/listings/{listingRef}/terms``; scopes
        ``write:marketplace``; needs action approval when it sets ``terms.price``: may raise
        ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceListing",
            await self._transport.call(
                "updateMarketplaceListingTerms",
                {"creator_id": creator_id, "listing_ref": listing_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def list_marketplace_negotiation_summaries(
        self,
        creator_id: str,
        *,
        proposals: str,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """List negotiation summaries — ``GET
        /partner/v1/accounts/{creatorId}/marketplace/negotiation-summaries``; scopes ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "listMarketplaceNegotiationSummaries",
                {"creator_id": creator_id},
                {"proposals": proposals},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_marketplace_seller_delivery(
        self,
        creator_id: str,
        order_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Get an order's delivery — ``GET
        /partner/v1/accounts/{creatorId}/marketplace/orders/{orderRef}/delivery``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "getMarketplaceSellerDelivery",
                {"creator_id": creator_id, "order_ref": order_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_marketplace_negotiations(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        state: _t.Literal["OPEN", "ACCEPTED", "DECLINED", "WITHDRAWN"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceNegotiationPage:
        """List negotiations — ``GET /partner/v1/accounts/{creatorId}/marketplace/proposals``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceNegotiationPage",
            await self._transport.call(
                "listMarketplaceNegotiations",
                {"creator_id": creator_id},
                {"limit": limit, "cursor": cursor, "state": state},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_marketplace_negotiations(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        state: _t.Literal["OPEN", "ACCEPTED", "DECLINED", "WITHDRAWN"] | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.MarketplaceNegotiation]:
        """Every ``items`` item of ``list_marketplace_negotiations``, page after page (follows ``nextCursor``
        into ``cursor``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_marketplace_negotiations(
                    creator_id,
                    limit=limit,
                    state=state,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, cursor)

    async def open_marketplace_negotiation(
        self,
        creator_id: str,
        body: _s.OpenMarketplaceNegotiationRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Open a negotiation — ``POST /partner/v1/accounts/{creatorId}/marketplace/proposals``; scopes
        ``money:marketplace``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "openMarketplaceNegotiation",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_marketplace_negotiation(
        self,
        creator_id: str,
        proposal_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceNegotiation:
        """Get a negotiation — ``GET /partner/v1/accounts/{creatorId}/marketplace/proposals/{proposalRef}``;
        scopes ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceNegotiation",
            await self._transport.call(
                "getMarketplaceNegotiation",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def accept_marketplace_negotiation(
        self,
        creator_id: str,
        proposal_ref: str,
        body: _s.MarketplaceNegotiationTransitionRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Accept a negotiation offer — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/proposals/{proposalRef}/accept``; scopes
        ``money:marketplace``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "acceptMarketplaceNegotiation",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def counter_marketplace_negotiation(
        self,
        creator_id: str,
        proposal_ref: str,
        body: _s.CounterMarketplaceNegotiationRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Send a counter-offer — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/proposals/{proposalRef}/counter``; scopes
        ``money:marketplace``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "counterMarketplaceNegotiation",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def decline_marketplace_negotiation(
        self,
        creator_id: str,
        proposal_ref: str,
        body: _s.MarketplaceNegotiationTransitionRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Decline a negotiation offer — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/proposals/{proposalRef}/decline``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "declineMarketplaceNegotiation",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def list_marketplace_negotiation_offers(
        self,
        creator_id: str,
        proposal_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """List a negotiation's offers — ``GET
        /partner/v1/accounts/{creatorId}/marketplace/proposals/{proposalRef}/offers``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "listMarketplaceNegotiationOffers",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def withdraw_marketplace_negotiation(
        self,
        creator_id: str,
        proposal_ref: str,
        body: _s.MarketplaceNegotiationTransitionRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Withdraw a negotiation offer — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/proposals/{proposalRef}/withdraw``; scopes
        ``money:marketplace``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "withdrawMarketplaceNegotiation",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def list_marketplace_inbox_requests(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        state: _t.Literal["DRAFT", "OPEN", "CLOSED"] | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceCustomRequestPage:
        """List custom requests — ``GET /partner/v1/accounts/{creatorId}/marketplace/requests/inbox``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceCustomRequestPage",
            await self._transport.call(
                "listMarketplaceInboxRequests",
                {"creator_id": creator_id},
                {"limit": limit, "cursor": cursor, "state": state},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    def iter_list_marketplace_inbox_requests(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        state: _t.Literal["DRAFT", "OPEN", "CLOSED"] | None = None,
        cursor: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> AsyncPaginator[_s.MarketplaceCustomRequest]:
        """Every ``items`` item of ``list_marketplace_inbox_requests``, page after page (follows
        ``nextCursor`` into ``cursor``).
        """
        async def fetch(page_cursor: str | None) -> Page[_t.Any]:
            return parse_page(
                await self.list_marketplace_inbox_requests(
                    creator_id,
                    limit=limit,
                    state=state,
                    cursor=page_cursor,
                    headers=headers,
                    request_id=request_id,
                    timeout=timeout,
                ),
                "items",
                "nextCursor",
            )

        return AsyncPaginator(fetch, cursor)

    async def get_marketplace_inbox_request(
        self,
        creator_id: str,
        request_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceInboxRequest:
        """Get a custom request — ``GET
        /partner/v1/accounts/{creatorId}/marketplace/requests/inbox/{requestRef}``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceInboxRequest",
            await self._transport.call(
                "getMarketplaceInboxRequest",
                {"creator_id": creator_id, "request_ref": request_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def decline_marketplace_inbox_request(
        self,
        creator_id: str,
        request_ref: str,
        body: _s.MarketplaceVersionRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Decline a custom request — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/requests/inbox/{requestRef}/decline``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "declineMarketplaceInboxRequest",
                {"creator_id": creator_id, "request_ref": request_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def list_marketplace_matches(
        self,
        creator_id: str,
        *,
        limit: int | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """List invitations — ``GET /partner/v1/accounts/{creatorId}/marketplace/requests/matches``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "listMarketplaceMatches",
                {"creator_id": creator_id},
                {"limit": limit},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_marketplace_match(
        self,
        creator_id: str,
        match_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Get an invitation — ``GET
        /partner/v1/accounts/{creatorId}/marketplace/requests/matches/{matchRef}``; scopes
        ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "getMarketplaceMatch",
                {"creator_id": creator_id, "match_ref": match_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def accept_marketplace_match(
        self,
        creator_id: str,
        match_ref: str,
        body: _s.MarketplaceEmptyRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Accept an invitation — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/requests/matches/{matchRef}/accept``; scopes
        ``money:marketplace``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "acceptMarketplaceMatch",
                {"creator_id": creator_id, "match_ref": match_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def decline_marketplace_match(
        self,
        creator_id: str,
        match_ref: str,
        body: _s.MarketplaceEmptyRequest,
        *,
        idempotency_key: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Decline an invitation — ``POST
        /partner/v1/accounts/{creatorId}/marketplace/requests/matches/{matchRef}/decline``; scopes
        ``write:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "declineMarketplaceMatch",
                {"creator_id": creator_id, "match_ref": match_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_marketplace_workspace(
        self,
        creator_id: str,
        *,
        states: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Get the marketplace workspace — ``GET /partner/v1/accounts/{creatorId}/marketplace/workspace``;
        scopes ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "getMarketplaceWorkspace",
                {"creator_id": creator_id},
                {"states": states},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_marketplace_workspace_counts(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.MarketplaceDocument:
        """Get the workspace counts — ``GET /partner/v1/accounts/{creatorId}/marketplace/workspace/counts``;
        scopes ``read:marketplace``.
        """
        return _t.cast(
            "_s.MarketplaceDocument",
            await self._transport.call(
                "getMarketplaceWorkspaceCounts",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    # ── AI ─────────────────────────────────────────────────────────────────────────────────────────────────

    async def list_ai_automations(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiItems:
        """List AI automations — ``GET /partner/v1/accounts/{creatorId}/ai/automations``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiItems",
            await self._transport.call(
                "listAiAutomations",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def create_ai_automation(
        self,
        creator_id: str,
        body: _s.AiAutomationCreateRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiAutomation:
        """Create an AI automation — ``POST /partner/v1/accounts/{creatorId}/ai/automations``; scopes
        ``write:ai``, ``write:automations``; needs action approval: may raise ``ApprovalRequiredError`` —
        re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiAutomation",
            await self._transport.call(
                "createAiAutomation",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_ai_automation(
        self,
        creator_id: str,
        automation_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiAutomation:
        """Get an AI automation — ``GET /partner/v1/accounts/{creatorId}/ai/automations/{automationRef}``;
        scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiAutomation",
            await self._transport.call(
                "getAiAutomation",
                {"creator_id": creator_id, "automation_ref": automation_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_ai_automation_events(
        self,
        creator_id: str,
        automation_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiItems:
        """List an automation's changes — ``GET
        /partner/v1/accounts/{creatorId}/ai/automations/{automationRef}/events``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiItems",
            await self._transport.call(
                "listAiAutomationEvents",
                {"creator_id": creator_id, "automation_ref": automation_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_ai_automation_projection(
        self,
        creator_id: str,
        automation_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiOpaqueObject:
        """Preview an automation run — ``GET
        /partner/v1/accounts/{creatorId}/ai/automations/{automationRef}/projection``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiOpaqueObject",
            await self._transport.call(
                "getAiAutomationProjection",
                {"creator_id": creator_id, "automation_ref": automation_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def publish_ai_automation_revision(
        self,
        creator_id: str,
        automation_ref: str,
        body: _s.AiAutomationRevisionRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiAutomation:
        """Publish an AI automation edit — ``POST
        /partner/v1/accounts/{creatorId}/ai/automations/{automationRef}/revisions``; scopes ``write:ai``,
        ``write:automations``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiAutomation",
            await self._transport.call(
                "publishAiAutomationRevision",
                {"creator_id": creator_id, "automation_ref": automation_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def list_ai_automation_runs_for(
        self,
        creator_id: str,
        automation_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiItems:
        """List an automation's runs — ``GET
        /partner/v1/accounts/{creatorId}/ai/automations/{automationRef}/runs``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiItems",
            await self._transport.call(
                "listAiAutomationRunsFor",
                {"creator_id": creator_id, "automation_ref": automation_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def run_ai_automation_now(
        self,
        creator_id: str,
        automation_ref: str,
        body: _s.AiAutomationRunRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiOpaqueObject:
        """Run an AI automation now — ``POST
        /partner/v1/accounts/{creatorId}/ai/automations/{automationRef}/runs``; scopes ``write:ai``,
        ``write:automations``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiOpaqueObject",
            await self._transport.call(
                "runAiAutomationNow",
                {"creator_id": creator_id, "automation_ref": automation_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def set_ai_automation_state(
        self,
        creator_id: str,
        automation_ref: str,
        body: _s.AiAutomationStateRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiAutomation:
        """Change an AI automation's state — ``POST
        /partner/v1/accounts/{creatorId}/ai/automations/{automationRef}/state``; scopes ``write:ai``,
        ``write:automations``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiAutomation",
            await self._transport.call(
                "setAiAutomationState",
                {"creator_id": creator_id, "automation_ref": automation_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_ai_automation_capabilities(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiAutomationCapabilities:
        """Get AI automation vocabularies — ``GET
        /partner/v1/accounts/{creatorId}/ai/automations/capabilities``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiAutomationCapabilities",
            await self._transport.call(
                "getAiAutomationCapabilities",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_ai_automation_runs(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiItems:
        """List recent AI automation runs — ``GET /partner/v1/accounts/{creatorId}/ai/automations/runs``;
        scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiItems",
            await self._transport.call(
                "listAiAutomationRuns",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_ai_automation_run(
        self,
        creator_id: str,
        run_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiOpaqueObject:
        """Get an AI automation run — ``GET /partner/v1/accounts/{creatorId}/ai/automations/runs/{runRef}``;
        scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiOpaqueObject",
            await self._transport.call(
                "getAiAutomationRun",
                {"creator_id": creator_id, "run_ref": run_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def cancel_ai_automation_run(
        self,
        creator_id: str,
        run_ref: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiOpaqueObject:
        """Stop an AI automation run — ``POST
        /partner/v1/accounts/{creatorId}/ai/automations/runs/{runRef}/cancel``; scopes ``write:ai``,
        ``write:automations``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiOpaqueObject",
            await self._transport.call(
                "cancelAiAutomationRun",
                {"creator_id": creator_id, "run_ref": run_ref},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def approve_ai_copilot_proposal(
        self,
        creator_id: str,
        proposal_ref: str,
        *,
        body: _s.AiCopilotProposalApproveRequest | None = None,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiCopilotProposalDecision:
        """Approve a copilot proposal — ``POST
        /partner/v1/accounts/{creatorId}/ai/copilot/proposals/{proposalRef}/approve``; scopes ``write:ai``;
        needs action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiCopilotProposalDecision",
            await self._transport.call(
                "approveAiCopilotProposal",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def reject_ai_copilot_proposal(
        self,
        creator_id: str,
        proposal_ref: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiCopilotProposalDecision:
        """Reject a copilot proposal — ``POST
        /partner/v1/accounts/{creatorId}/ai/copilot/proposals/{proposalRef}/reject``; scopes ``write:ai``;
        needs action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiCopilotProposalDecision",
            await self._transport.call(
                "rejectAiCopilotProposal",
                {"creator_id": creator_id, "proposal_ref": proposal_ref},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def submit_ai_copilot_turn(
        self,
        creator_id: str,
        body: _s.AiCopilotTurnRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiCopilotTurnEnvelope:
        """Submit a copilot turn — ``POST /partner/v1/accounts/{creatorId}/ai/copilot/turns``; scopes
        ``write:ai``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiCopilotTurnEnvelope",
            await self._transport.call(
                "submitAiCopilotTurn",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_ai_copilot_turn(
        self,
        creator_id: str,
        turn_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiCopilotTurnEnvelope:
        """Get a copilot turn — ``GET /partner/v1/accounts/{creatorId}/ai/copilot/turns/{turnRef}``; scopes
        ``read:ai``.
        """
        return _t.cast(
            "_s.AiCopilotTurnEnvelope",
            await self._transport.call(
                "getAiCopilotTurn",
                {"creator_id": creator_id, "turn_ref": turn_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def submit_ai_voice(
        self,
        creator_id: str,
        body: _s.AiVoiceRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiVoiceAccepted:
        """Generate speech — ``POST /partner/v1/accounts/{creatorId}/ai/copilot/voice``; scopes ``write:ai``,
        ``write:ai:voice``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiVoiceAccepted",
            await self._transport.call(
                "submitAiVoice",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def send_ai_fan_reply(
        self,
        creator_id: str,
        body: _s.AiFanReplySendRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiFanReplySent:
        """Send an AI-assisted fan reply — ``POST /partner/v1/accounts/{creatorId}/ai/fan-replies/sends``;
        scopes ``write:ai``, ``write:messages``; needs action approval: may raise ``ApprovalRequiredError``
        — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiFanReplySent",
            await self._transport.call(
                "sendAiFanReply",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def create_ai_fan_reply_suggestion(
        self,
        creator_id: str,
        body: _s.AiFanReplySuggestionRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiFanReplySuggestionAccepted:
        """Draft a reply to a fan — ``POST /partner/v1/accounts/{creatorId}/ai/fan-replies/suggestions``;
        scopes ``write:ai``, ``read:messages``; needs action approval: may raise ``ApprovalRequiredError``
        — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiFanReplySuggestionAccepted",
            await self._transport.call(
                "createAiFanReplySuggestion",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_ai_fan_reply_suggestion(
        self,
        creator_id: str,
        suggestion_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiFanReplySuggestion:
        """Get a drafted reply — ``GET
        /partner/v1/accounts/{creatorId}/ai/fan-replies/suggestions/{suggestionRef}``; scopes ``read:ai``,
        ``read:messages``.
        """
        return _t.cast(
            "_s.AiFanReplySuggestion",
            await self._transport.call(
                "getAiFanReplySuggestion",
                {"creator_id": creator_id, "suggestion_ref": suggestion_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def get_ai_identity_minimal(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiIdentityMinimalEnvelope:
        """Get the creator's AI identity — ``GET /partner/v1/accounts/{creatorId}/ai/identity``; scopes
        ``read:ai``.
        """
        return _t.cast(
            "_s.AiIdentityMinimalEnvelope",
            await self._transport.call(
                "getAiIdentityMinimal",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def create_ai_studio_image(
        self,
        creator_id: str,
        body: _s.AiStudioImageRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiGenerationEnvelope:
        """Generate an AI image — ``POST /partner/v1/accounts/{creatorId}/ai/studio/images``; scopes
        ``write:ai``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiGenerationEnvelope",
            await self._transport.call(
                "createAiStudioImage",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_ai_studio_image(
        self,
        creator_id: str,
        generation_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiGenerationEnvelope:
        """Get an image generation — ``GET
        /partner/v1/accounts/{creatorId}/ai/studio/images/{generationRef}``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiGenerationEnvelope",
            await self._transport.call(
                "getAiStudioImage",
                {"creator_id": creator_id, "generation_ref": generation_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def cancel_ai_studio_image(
        self,
        creator_id: str,
        generation_ref: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiStudioCancelResult:
        """Cancel an image generation — ``POST
        /partner/v1/accounts/{creatorId}/ai/studio/images/{generationRef}/cancel``; scopes ``write:ai``;
        needs action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiStudioCancelResult",
            await self._transport.call(
                "cancelAiStudioImage",
                {"creator_id": creator_id, "generation_ref": generation_ref},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_ai_studio_image_family(
        self,
        creator_id: str,
        generation_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiGenerationList:
        """List an image generation's family — ``GET
        /partner/v1/accounts/{creatorId}/ai/studio/images/{generationRef}/family``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiGenerationList",
            await self._transport.call(
                "getAiStudioImageFamily",
                {"creator_id": creator_id, "generation_ref": generation_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def reroll_ai_studio_image(
        self,
        creator_id: str,
        generation_ref: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiGenerationEnvelope:
        """Request an image reroll — ``POST
        /partner/v1/accounts/{creatorId}/ai/studio/images/{generationRef}/rerolls``; scopes ``write:ai``;
        needs action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiGenerationEnvelope",
            await self._transport.call(
                "rerollAiStudioImage",
                {"creator_id": creator_id, "generation_ref": generation_ref},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def vary_ai_studio_image(
        self,
        creator_id: str,
        generation_ref: str,
        body: _s.AiStudioVariationRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiGenerationEnvelope:
        """Request an image variation — ``POST
        /partner/v1/accounts/{creatorId}/ai/studio/images/{generationRef}/variations``; scopes
        ``write:ai``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiGenerationEnvelope",
            await self._transport.call(
                "varyAiStudioImage",
                {"creator_id": creator_id, "generation_ref": generation_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def list_ai_studio_presets(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiStudioPresets:
        """List AI image presets — ``GET /partner/v1/accounts/{creatorId}/ai/studio/presets``; scopes
        ``read:ai``.
        """
        return _t.cast(
            "_s.AiStudioPresets",
            await self._transport.call(
                "listAiStudioPresets",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def list_ai_workflows(
        self,
        creator_id: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowList:
        """List workflow recipes — ``GET /partner/v1/accounts/{creatorId}/ai/workflows``; scopes ``read:ai``.
        """
        return _t.cast(
            "_s.AiWorkflowList",
            await self._transport.call(
                "listAiWorkflows",
                {"creator_id": creator_id},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def create_ai_workflow(
        self,
        creator_id: str,
        body: _s.AiWorkflowDefinitionRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowEnvelope:
        """Create a workflow recipe — ``POST /partner/v1/accounts/{creatorId}/ai/workflows``; scopes
        ``write:ai``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiWorkflowEnvelope",
            await self._transport.call(
                "createAiWorkflow",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_ai_workflow(
        self,
        creator_id: str,
        workflow_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowEnvelope:
        """Get a workflow recipe — ``GET /partner/v1/accounts/{creatorId}/ai/workflows/{workflowRef}``; scopes
        ``read:ai``.
        """
        return _t.cast(
            "_s.AiWorkflowEnvelope",
            await self._transport.call(
                "getAiWorkflow",
                {"creator_id": creator_id, "workflow_ref": workflow_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def publish_ai_workflow_revision(
        self,
        creator_id: str,
        workflow_ref: str,
        body: _s.AiWorkflowDefinitionRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowEnvelope:
        """Publish a new workflow revision — ``POST
        /partner/v1/accounts/{creatorId}/ai/workflows/{workflowRef}/revisions``; scopes ``write:ai``; needs
        action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiWorkflowEnvelope",
            await self._transport.call(
                "publishAiWorkflowRevision",
                {"creator_id": creator_id, "workflow_ref": workflow_ref},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_ai_workflow_revision(
        self,
        creator_id: str,
        workflow_ref: str,
        revision: int,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowEnvelope:
        """Get a workflow revision — ``GET
        /partner/v1/accounts/{creatorId}/ai/workflows/{workflowRef}/revisions/{revision}``; scopes
        ``read:ai``.
        """
        return _t.cast(
            "_s.AiWorkflowEnvelope",
            await self._transport.call(
                "getAiWorkflowRevision",
                {"creator_id": creator_id, "workflow_ref": workflow_ref, "revision": revision},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def remix_ai_workflow(
        self,
        creator_id: str,
        body: _s.AiWorkflowRemixRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowEnvelope:
        """Create a recipe from a run — ``POST /partner/v1/accounts/{creatorId}/ai/workflows/remixes``; scopes
        ``write:ai``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiWorkflowEnvelope",
            await self._transport.call(
                "remixAiWorkflow",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def list_ai_workflow_runs(
        self,
        creator_id: str,
        *,
        workflow: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowRunList:
        """List workflow runs — ``GET /partner/v1/accounts/{creatorId}/ai/workflows/runs``; scopes
        ``read:ai``.
        """
        return _t.cast(
            "_s.AiWorkflowRunList",
            await self._transport.call(
                "listAiWorkflowRuns",
                {"creator_id": creator_id},
                {"workflow": workflow},
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def start_ai_workflow_run(
        self,
        creator_id: str,
        body: _s.AiWorkflowRunRequest,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowRunEnvelope:
        """Start a workflow run — ``POST /partner/v1/accounts/{creatorId}/ai/workflows/runs``; scopes
        ``write:ai``; needs action approval: may raise ``ApprovalRequiredError`` — re-send with
        ``approval_id=``.
        """
        return _t.cast(
            "_s.AiWorkflowRunEnvelope",
            await self._transport.call(
                "startAiWorkflowRun",
                {"creator_id": creator_id},
                None,
                body,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )

    async def get_ai_workflow_run(
        self,
        creator_id: str,
        run_ref: str,
        *,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowRunEnvelope:
        """Get a workflow run — ``GET /partner/v1/accounts/{creatorId}/ai/workflows/runs/{runRef}``; scopes
        ``read:ai``.
        """
        return _t.cast(
            "_s.AiWorkflowRunEnvelope",
            await self._transport.call(
                "getAiWorkflowRun",
                {"creator_id": creator_id, "run_ref": run_ref},
                None,
                None,
                CallOptions(request_id=request_id, timeout=timeout, headers=headers),
            ),
        )

    async def rerun_ai_workflow_run(
        self,
        creator_id: str,
        run_ref: str,
        *,
        idempotency_key: str | None = None,
        approval_id: str | None = None,
        headers: Headers = None,
        request_id: str | None = None,
        timeout: Timeout = None,
    ) -> _s.AiWorkflowRunEnvelope:
        """Run a workflow revision again — ``POST
        /partner/v1/accounts/{creatorId}/ai/workflows/runs/{runRef}/reruns``; scopes ``write:ai``; needs
        action approval: may raise ``ApprovalRequiredError`` — re-send with ``approval_id=``.
        """
        return _t.cast(
            "_s.AiWorkflowRunEnvelope",
            await self._transport.call(
                "rerunAiWorkflowRun",
                {"creator_id": creator_id, "run_ref": run_ref},
                None,
                None,
                CallOptions(
                    idempotency_key=idempotency_key,
                    approval_id=approval_id,
                    request_id=request_id,
                    timeout=timeout,
                    headers=headers,
                ),
            ),
        )
