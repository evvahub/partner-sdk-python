"""The wire contract, in ONE place.

Every endpoint path, query parameter, header, response field name and protocol constant the SDK uses
lives in this module, so that a reviewer can diff the SDK against the server without reading the client.

Sources (re-read them when the server changes):

* REST — the OpenAPI document (``openapi.yaml``). The operation table (:data:`OPERATIONS`, method + path of
  every operation) is GENERATED from it into ``_generated/spec.py``; the path constants below name entries of
  that table for the hand-written helpers.
* Events — the AsyncAPI document (``asyncapi.yaml``; ``IntegrationEventType``, generated into
  :data:`EVENT_TYPES`).
* Realtime — the server's realtime protocol (envelope, frame types, error codes, resume, WebSocket close
  codes), which the browser realtime client mirrors as well.
* Webhooks — the Standard Webhooks specification and the shared webhook test vectors.

SERVED
    Every operation of the public API description is ``SERVED`` in the manifest, and nothing else is listed.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Final

from ._generated.spec import EVENT_DATA_SCHEMAS as _EVENT_DATA_SCHEMAS
from ._generated.spec import EVENT_TYPES as _ASYNCAPI_EVENT_TYPES
from ._generated.spec import OPERATION_SPECS
from ._opspec import SERVED_ACCESS, OperationSpec
from ._version import __version__

# ── REST: prefix, auth ─────────────────────────────────────────────────────────────────────────────

API_PREFIX: Final = "/partner/v1"

#: issueToken: ``client_credentials`` with ``client_secret_basic`` / ``client_secret_post`` /
#: ``private_key_jwt`` -> openapi ``ApplicationTokenResponse`` {access_token, token_type, expires_in: 900,
#: scope} — no refresh token; refusals are RFC 6749 section 5.2 bodies (``OAuthTokenError``).
TOKEN_PATH: Final = f"{API_PREFIX}/oauth/token"
#: revokeToken: RFC 7009 for an application token with the token endpoint's client authentication
#: (openapi ``ApplicationTokenRevocationRequest``).
REVOKE_PATH: Final = f"{API_PREFIX}/oauth/revoke"

GRANT_TYPE_CLIENT_CREDENTIALS: Final = "client_credentials"
CLIENT_ASSERTION_TYPE_JWT_BEARER: Final = "urn:ietf:params:oauth:client-assertion-type:jwt-bearer"
#: A client assertion lives at most five minutes.
MAX_CLIENT_ASSERTION_LIFETIME_SECONDS: Final = 300
#: Application tokens live 900 s. Used only when a token response omits ``expires_in``.
DEFAULT_EXPIRES_IN_SECONDS: Final = 900
#: Opaque; the SDK never parses a token. Listed only so redaction can recognise one.
ACCESS_TOKEN_PREFIXES: Final = ("evpa_live_", "evpa_test_")

# ── REST: resources (paths are ``str.format`` templates; ids are percent-encoded by the caller) ───
#
# Every path below is the template of a GENERATED operation (contract.OPERATIONS, from openapi.yaml 1.5.0);
# the helpers in client.py / async_client.py use them, ``client.operations`` covers every other operation.

APP_ME_PATH: Final = f"{API_PREFIX}/app/me"  # getApplicationMe: {application: {id, …}, agency, scopes, …}
APP_CAPABILITIES_PATH: Final = f"{API_PREFIX}/app/capabilities"  # getApplicationCapabilities
ACCOUNTS_PATH: Final = f"{API_PREFIX}/accounts"  # listAccounts: {items: [Account]}
_ACCOUNT: Final = f"{API_PREFIX}/accounts/{{creator_id}}"

#: listConversations: offset (skip/take) AND keyset (cursor/updatedSince/limit) paging; the helper uses the
#: keyset.
CONVERSATIONS_PATH: Final = f"{_ACCOUNT}/conversations"
#: getBuyerContext: the minimal buyer context, with the application's pairwise ``buyerRef``.
CONVERSATION_CONTEXT_PATH: Final = f"{_ACCOUNT}/conversations/{{conversation_id}}/context"
#: markConversationRead: no body; answers ``{id, lastMessageAt, unreadCount}``.
CONVERSATION_READ_PATH: Final = f"{_ACCOUNT}/conversations/{{conversation_id}}/read"
#: listMessages (take, before, after) / sendMessage.
MESSAGES_PATH: Final = f"{_ACCOUNT}/conversations/{{conversation_id}}/messages"
#: sendPaidMessage — ``conditional``: may answer 202 APPROVAL_REQUIRED under the agency's approval policy.
#: Body = openapi SendPaidMessageRequest (additionalProperties false): price, attachments, body, blurPreview,
#: viewOnce, expiresAt. The two quotes take the same body.
PAID_MESSAGES_PATH: Final = f"{_ACCOUNT}/conversations/{{conversation_id}}/paid-messages"
PAID_MESSAGE_QUOTE_PATH: Final = f"{_ACCOUNT}/conversations/{{conversation_id}}/paid-messages/quote"
CREATOR_PAID_PRICE_QUOTE_PATH: Final = f"{_ACCOUNT}/paid-messages/quote"
#: getMessageStatus — the REAL status: receipt sent | delivered | read, paid.purchased.
MESSAGE_STATUS_PATH: Final = f"{_ACCOUNT}/conversations/{{conversation_id}}/messages/{{message_id}}/status"
# Conversation leases: GET …/lease -> ConversationCoordination {conversationId, lease,
# automation, handoff} (read:messages); POST …/lease {action: acquire|renew|release, ttlSeconds?,
# fencingToken?} -> ConversationLease {conversationId, fencingToken, expiresAt, holder, heldByYou, released:
# false} or {conversationId, released: true}, 409 LEASE_HELD (Retry-After) | STALE_FENCING_TOKEN |
# AUTOMATION_PAUSED; POST …/handoff {to?, fencingToken?, reason?} -> HandoffResult {conversationId, status,
# to, applicationId} (`note` is refused; an application hands to HUMAN only). The fencing token is a decimal
# string, passed back verbatim. Not keyed by Idempotency-Key (renew/release are idempotent by token; an
# acquire is never retried).
CONVERSATION_LEASE_PATH: Final = f"{_ACCOUNT}/conversations/{{conversation_id}}/lease"
CONVERSATION_HANDOFF_PATH: Final = f"{_ACCOUNT}/conversations/{{conversation_id}}/handoff"

# listSubscribers, listFanLists and getFanList are all served.
SUBSCRIBERS_PATH: Final = f"{_ACCOUNT}/subscribers"
FAN_LISTS_PATH: Final = f"{_ACCOUNT}/fan-lists"
FAN_LIST_PATH: Final = f"{_ACCOUNT}/fan-lists/{{list_key}}"

# Buyer interest (scope ``read:buyer_interest``, never part of a creator's default consent).
# listBuyerInterest: {items: [BuyerInterestSummary], nextCursor} — `since` (an instant or YYYY-MM-DD, at most
# 30 days back; 7 days by default), `signal`, `cursor` (continues the window and signal it was issued for),
# `limit` 1..100 (50); a page can be short or empty while nextCursor is not null. getBuyerInterest: {interest,
# days[]}, 404 NOT_FOUND for a buyer the reference does not resolve to, who stopped sharing activity or showed
# no interest in the window. openBuyerConversation (also ``write:messages``): no body, no Idempotency-Key (a
# repeat returns the same conversation) -> {conversationId, opened, coldContact}; 409 BUYER_NOT_CONTACTABLE
# (details.reason), 429 COLD_CONTACT_LIMIT_REACHED (Retry-After). Every instant in the answers is rounded
# down to the start of its UTC hour.
BUYER_INTEREST_PATH: Final = f"{_ACCOUNT}/buyer-interest"
BUYER_INTEREST_DETAIL_PATH: Final = f"{_ACCOUNT}/buyers/{{buyer_ref}}/interest"
BUYER_CONVERSATION_PATH: Final = f"{_ACCOUNT}/buyers/{{buyer_ref}}/conversation"
Q_SINCE: Final = "since"
Q_SIGNAL: Final = "signal"
#: listBuyerInterest's page size bound.
BUYER_INTEREST_MAX_LIMIT: Final = 100

#: simulateSandboxInterest (a SANDBOX application, for a sandbox creator of its agency): body {signal,
#: contentId?, conversationId?}; ``contentId`` is required for the signals in
#: :data:`BUYER_INTEREST_CONTENT_SIGNALS`. Idempotency-Key optional (a retry answers 200 with the first
#: outcome).
SANDBOX_SIMULATE_INTEREST_PATH: Final = f"{API_PREFIX}/sandbox/creators/{{creator_id}}/simulate/interest"
F_SIGNAL: Final = "signal"
F_CONTENT_ID: Final = "contentId"
F_CONVERSATION_ID: Final = "conversationId"

#: listMediaAssets: keyset (cursor/limit) paging, `library` filter.
MEDIA_ASSETS_PATH: Final = f"{_ACCOUNT}/media/assets"
MEDIA_UPLOADS_PATH: Final = f"{_ACCOUNT}/media/uploads"
MEDIA_UPLOAD_FINALIZE_PATH: Final = f"{_ACCOUNT}/media/uploads/{{upload_session_id}}/finalize"
#: createMediaFetchGrant: a one-shot grant redeemed by fetchMediaAssetBytes.
MEDIA_FETCH_GRANT_PATH: Final = f"{_ACCOUNT}/media/assets/{{media_asset_id}}/fetch-grant"

# Content and profile. The list pages by skip/take and filters by status.
CONTENT_PATH: Final = f"{_ACCOUNT}/content"
CONTENT_ITEM_PATH: Final = f"{_ACCOUNT}/content/{{content_id}}"
CONTENT_ATTACHMENT_PATH: Final = f"{_ACCOUNT}/content/{{content_id}}/attachments/{{media_asset_id}}"
#: The handle is read-only for applications; creators are keyed by ``creatorId``.
PROFILE_PATH: Final = f"{_ACCOUNT}/profile"
Q_STATUS: Final = "status"

#: listMassMessages pages by skip/take; the body is returned as-is (as in the TypeScript SDK).
MASS_MESSAGES_PATH: Final = f"{_ACCOUNT}/mass-messages"
# The placeholder is `mid`, the OpenAPI parameter name (the manifest compares parameter names).
MASS_MESSAGE_QUEUE_PATH: Final = f"{_ACCOUNT}/mass-messages/{{mid}}/queue"
MASS_MESSAGE_CANCEL_PATH: Final = f"{_ACCOUNT}/mass-messages/{{mid}}/cancel"

AUTOMATIONS_PATH: Final = f"{_ACCOUNT}/message-automations"
#: get / upsert / delete of one trigger's automation, all served (the upsert declares authorship).
AUTOMATION_PATH: Final = f"{_ACCOUNT}/message-automations/{{trigger}}"
AUTOMATION_HISTORY_PATH: Final = f"{_ACCOUNT}/message-automations/{{trigger}}/history"
ICE_BREAKER_PATH: Final = f"{_ACCOUNT}/ice-breaker"

#: bulkSendMessages: {items: [{creatorId, conversationId, body, attachments?, authorship?,
#: operatorRef?}]}, at most 100, under ONE batch Idempotency-Key -> 207 {items: [{index, status, message?,
#: error?}]}.
BULK_MESSAGES_PATH: Final = f"{API_PREFIX}/bulk/messages"
BULK_MAX_ITEMS: Final = 100

#: listEvents (the durable event feed): page {items, nextCursor, hasMore}; `after` omitted = the retention
#: horizon; `limit` 1..1000; 410 CURSOR_EXPIRED. The cursor is opaque (`c1.<payload>.<tag>`).
EVENTS_PATH: Final = f"{API_PREFIX}/events"
# Feed consumer groups: GET ?consumer=&partitions=&fencingToken= -> {consumer, cursor, fencingToken,
# leaseExpiresAt, partitions} (acquire, take over or renew the partition lease; 409 LEASE_HELD + Retry-After);
# POST {consumer, cursor, fencingToken} -> {consumer, leaseExpiresAt} (409 STALE_FENCING_TOKEN / NOT_LEASED).
# The fencing token is a decimal STRING on the wire.
EVENTS_CHECKPOINTS_PATH: Final = f"{API_PREFIX}/events/checkpoints"

# ── REST: query parameters ─────────────────────────────────────────────────────────────────────────

Q_CURSOR: Final = "cursor"
Q_LIMIT: Final = "limit"
Q_BEFORE: Final = "before"
Q_AFTER: Final = "after"
Q_LIBRARY: Final = "library"
Q_KIND: Final = "kind"
Q_GRANT: Final = "grant"
Q_SKIP: Final = "skip"  # offset paging (subscribers, media assets, content, mass messages)
#: Also the SERVED page size of message history (openapi listMessages: take, before, after).
Q_TAKE: Final = "take"
Q_CONSUMER: Final = "consumer"  # GET /events/checkpoints
Q_PARTITIONS: Final = "partitions"  # comma-separated partition numbers 0..15
Q_FENCING_TOKEN: Final = "fencingToken"  # renew the lease this token holds

# ── REST: response / request field names ───────────────────────────────────────────────────────────

F_ITEMS: Final = "items"
F_ROLE: Final = "role"
F_NEXT_CURSOR: Final = "nextCursor"
F_HAS_MORE: Final = "hasMore"
F_MESSAGES: Final = "messages"
F_MESSAGE: Final = "message"
F_EVENTS: Final = "events"
F_CONVERSATION: Final = "conversation"

F_BODY: Final = "body"
F_ATTACHMENTS: Final = "attachments"
F_REPLY_TO_MESSAGE_REF: Final = "replyToMessageRef"
F_AUTHORSHIP: Final = "authorship"
# openapi SendMessageRequest: the conditional send (409 CONVERSATION_ADVANCED) and the lease's fencing
# token (409 STALE_FENCING_TOKEN), sent as the decimal string the lease answered.
F_EXPECTED_LAST_MESSAGE_ID: Final = "expectedLastMessageId"
F_FENCING_TOKEN: Final = "fencingToken"
F_EXPECTED_REVISION: Final = "expectedRevision"
#: sendAiFanReply names its conversation in the body.
F_CONVERSATION_REF: Final = "conversationRef"

#: The writes into a conversation that, under a live lease, must carry that lease's CURRENT fencing token —
#: the holder's own included; without it the platform answers 409 ``LEASE_HELD``, with an old one 409
#: ``STALE_FENCING_TOKEN``. The client attaches the token of a lease it holds to each of them (in the body;
#: retract and unpin in the query; the bulk send per item) and never sends one of them without it.
LEASE_FENCED_OPERATIONS: Final = frozenset(
    {
        "sendMessage",
        "sendPaidMessage",
        "sendAiFanReply",
        "bulkSendMessages",
        "editMessage",
        "retractMessage",
        "toggleMessageReaction",
        "pinMessage",
        "unpinMessage",
    }
)
#: The fenced writes whose token travels in the query (``?fencingToken=``), not in the body.
LEASE_FENCED_BY_QUERY: Final = frozenset({"retractMessage", "unpinMessage"})
F_PRICE: Final = "price"
F_PRICE_MINOR: Final = "minor"
F_PRICE_CURRENCY: Final = "currency"

F_MEDIA_ASSET_ID: Final = "mediaAssetId"
F_FREE_SAMPLE: Final = "freeSample"
F_BLUR_PREVIEW: Final = "blurPreview"
F_SEGMENT_CRITERIA: Final = "segmentCriteria"
F_SCHEDULED_AT: Final = "scheduledAt"
F_LEASE_ACTION: Final = "action"  # manageConversationLease
F_TTL_SECONDS: Final = "ttlSeconds"  # manageConversationLease
F_REASON: Final = "reason"  # handoffConversation
F_CONSUMER: Final = "consumer"  # commitEventCheckpoint
F_VIEW_ONCE: Final = "viewOnce"
F_EXPIRES_AT: Final = "expiresAt"

#: ``POST /media/uploads`` body (the server refuses unknown keys).
F_UPLOAD_KIND: Final = "kind"
F_UPLOAD_MIME_TYPE: Final = "mimeType"
F_UPLOAD_SIZE_BYTES: Final = "sizeBytes"
F_UPLOAD_SHA256: Final = "sha256"
F_UPLOAD_LIBRARY: Final = "library"

F_UPLOAD_SESSION: Final = "uploadSession"
F_UPLOAD: Final = "upload"
F_ASSET: Final = "asset"
F_REPLAYED: Final = "replayed"

#: What an application may DECLARE as a message's authorship. An external application is not necessarily
#: AI: a person may write through a third-party CRM. The server applies one rule:
#:   AI_AUTOMATED                          <- scope ``write:messages:automated`` (the default here);
#: HUMAN_AUTHORED / AI_DRAFTED_HUMAN_SENT <- scope ``write:messages:operator`` AND an ``operatorRef`` (the
#: CRM's opaque operator id). Anything else (AI_GENERATED_APPROVED, UNRECORDED, PLATFORM_AUTOMATED) is ``400
#: AUTHORSHIP_INVALID``; a missing declaration ``400 AUTHORSHIP_REQUIRED``; one the creator's consent does not
#: cover ``403 AUTHORSHIP_NOT_PERMITTED``. The buyer sees an ordinary creator message either way — source and
#: authorship are the agency's records.
AUTHORSHIP_VALUES: Final = ("AI_AUTOMATED", "HUMAN_AUTHORED", "AI_DRAFTED_HUMAN_SENT")
#: The declarations that name a live operator: they need ``write:messages:operator`` and ``operatorRef``.
OPERATOR_AUTHORSHIPS: Final = ("HUMAN_AUTHORED", "AI_DRAFTED_HUMAN_SENT")
AUTHORSHIP_AI_AUTOMATED: Final = "AI_AUTOMATED"
DEFAULT_AUTHORSHIP: Final = AUTHORSHIP_AI_AUTOMATED
SCOPE_OPERATOR_AUTHORSHIP: Final = "write:messages:operator"
SCOPE_AUTOMATED_AUTHORSHIP: Final = "write:messages:automated"
#: ``operatorRef``: 1..64 printable ASCII characters, no surrounding whitespace (the server's rule, mirrored
#: below); stored for the agency's audit only, never shown to a buyer.
F_OPERATOR_REF: Final = "operatorRef"
OPERATOR_REF_MAX: Final = 64
OPERATOR_REF_PATTERN: Final = re.compile(r"^[\x21-\x7e](?:[\x20-\x7e]*[\x21-\x7e])?$")
# Every send that records authorship (direct messages, bulk items, the order chat, paid and mass messages)
# accepts `authorship` and `operatorRef`; the send helpers validate and send them.

#: Chat money (the server's rule): whole minor units as a decimal string, USD only. As in the TypeScript
#: SDK, the SDK checks the shape and the currency; amount bounds (100…1 000 000 today) and per-application
#: price ceilings are the server's to enforce.
CHAT_MONEY_CURRENCY: Final = "USD"

LEASE_ACTION_ACQUIRE: Final = "acquire"
LEASE_ACTION_RENEW: Final = "renew"
LEASE_ACTION_RELEASE: Final = "release"
#: Lease TTL 60 s by default, 15-300 s accepted (the server clamps too); renewal at a third of the granted
#: life.
LEASE_DEFAULT_TTL_SECONDS: Final = 60
LEASE_MIN_TTL_SECONDS: Final = 15
LEASE_MAX_TTL_SECONDS: Final = 300
LEASE_RENEW_FRACTION: Final = 1 / 3
EVENT_LEASE_LOST: Final = "lease.lost"

#: The one-part upload descriptor method.
UPLOAD_METHOD_PUT: Final = "PUT"
#: Resumable uploads: a create that declared ``supportsResumable`` may answer ``{method: MULTIPART,
#: partSizeBytes, partCount, maxConcurrency}``: sign part URLs with ``signUploadParts`` (at most 64 part
#: numbers per call), PUT every part (each but the last exactly ``partSizeBytes``, no extra headers), then
#: finalize; ``abortUploadSession`` gives the parts up. The storage provider's part listing at finalize is the
#: only authority on what landed.
UPLOAD_METHOD_MULTIPART: Final = "MULTIPART"
F_UPLOAD_SUPPORTS_RESUMABLE: Final = "supportsResumable"
F_PART_NUMBERS: Final = "partNumbers"
SIGN_PARTS_MAX: Final = 64

# ── Scopes ─────────────────────────────────────────────────────────────────────────────────────────

#: The application scope vocabulary: the server's application scope catalogue plus the words added as the
#: operations that need them open (``read:revenue`` is separate from ``read:analytics``; among the commercial
#: scopes there is NO ``money:content``) — the same list as the TypeScript and Go SDKs. Informational: the
#: server decides. Off by default: every ``money:*``, ``delete:*`` and ``write:orders:fulfilment``.
#: Creators are keyed by ``creatorId``; the handle is display-only and read-only for applications.
APPLICATION_SCOPES: Final = (
    "read:profile",
    "write:profile",
    "read:messages",
    "write:messages",
    "write:messages:automated",
    "write:messages:operator",
    "write:messages:view_once",
    "write:blocks",
    "write:reports",
    "read:subscribers",
    "write:subscribers",
    "read:subscribers:spend",
    "read:presence",
    "read:notes",
    "write:notes",
    "read:buyer_context",
    "read:buyer_interest",
    "read:receipts",
    "read:content",
    "write:content",
    "delete:content",
    "read:media",
    "write:media",
    "delete:media",
    "money:media",
    "read:analytics",
    "read:revenue",
    "write:goals",
    "read:links",
    "write:links",
    "money:subscription",
    "money:storefront",
    "delete:storefront_link",
    "delete:comments",
    "read:mass_messages",
    "write:mass_messages",
    "read:ice_breaker",
    "write:ice_breaker",
    "read:automations",
    "write:automations",
    "write:automations:enable",
    "write:paid_messages",
    "read:marketplace",
    "write:marketplace",
    "money:marketplace",
    "read:orders",
    "write:orders",
    "write:orders:fulfilment",
    "read:ai",
    "write:ai",
    "write:ai:voice",
)
#: Buyer interest: the summary, a buyer's detail, opening a first conversation (with ``write:messages``), the
#: ``buyer.interest`` event and its sandbox simulation. Never part of a creator's default consent.
SCOPE_READ_BUYER_INTEREST: Final = "read:buyer_interest"

# ── REST: headers ──────────────────────────────────────────────────────────────────────────────────

H_AUTHORIZATION: Final = "Authorization"
H_IDEMPOTENCY_KEY: Final = "Idempotency-Key"
#: Action approval: an application's price-bearing or conditional call may answer
#: ``202 {code: APPROVAL_REQUIRED, approvalId}``; once a person approves it, the call is re-sent with this
#: header.
# openapi ApprovalRequired: the 202 names `approvalId`; the approved re-send carries this header and the
# SAME payload (the approval binds it and is spent once). Reuse the first call's idempotency_key on the
# re-send.
H_APPROVAL_ID: Final = "Partner-Approval-Id"
H_REQUEST_ID: Final = "X-Request-Id"
H_RETRY_AFTER: Final = "Retry-After"
H_USER_AGENT: Final = "User-Agent"
# OpenAPI 1.4.0: every response carries API-Version: v1; a deprecated operation adds Deprecation (RFC
#   9745) / Sunset (RFC 8594) / Link — the SDK warns once per operation (_http.note_deprecation).
H_API_VERSION: Final = "API-Version"
H_DEPRECATION: Final = "Deprecation"
H_SUNSET: Final = "Sunset"

#: The server's ``Idempotency-Key`` rule, as openapi states it for the application key space
#: (ApprovalRequired: 1..128 of [A-Za-z0-9_-]).
IDEMPOTENCY_KEY_PATTERN: Final = re.compile(r"^[A-Za-z0-9_-]{1,128}$")
#: The server's request id rule. An id outside it is replaced.
REQUEST_ID_PATTERN: Final = re.compile(r"^[A-Za-z0-9._-]{1,128}$")

# ── REST: error envelope and codes ─────────────────────────────────────────────────────────────────

#: ``{code, error, details?, requestId}``. OAuth errors use RFC 6749 ``{error, error_description}``.
E_CODE: Final = "code"
E_MESSAGE: Final = "error"
E_DETAILS: Final = "details"
E_REQUEST_ID: Final = "requestId"
E_OAUTH_DESCRIPTION: Final = "error_description"

# openapi `Error` (1.4.0): {code, error, details?, requestId} on every route; `KnownErrorCode` is the
# catalogue (open — branch on status for an unknown code).
CODE_CURSOR_EXPIRED: Final = "CURSOR_EXPIRED"  # 410 on the durable feed
# 410 from the deprecated legacy webhook registration (never an application operation: webhook endpoints
# are managed by agency staff in the Partner Hub).
CODE_WEBHOOKS_MOVED: Final = "WEBHOOKS_MOVED"
CODE_APPROVAL_REQUIRED: Final = "APPROVAL_REQUIRED"  # 202: a person must approve (action approval)
CODE_IDEMPOTENCY_KEY_REUSED: Final = "IDEMPOTENCY_KEY_REUSED"  # 409: same key, different request
CODE_IDEMPOTENCY_IN_PROGRESS: Final = "IDEMPOTENCY_IN_PROGRESS"  # 409 + Retry-After
# Conversation lease refusals (409; never retried by the SDK).
CODE_LEASE_HELD: Final = "LEASE_HELD"  # another holder; Retry-After when its end is known
CODE_STALE_FENCING_TOKEN: Final = "STALE_FENCING_TOKEN"  # the lease this token named is gone
CODE_CONVERSATION_ADVANCED: Final = "CONVERSATION_ADVANCED"  # conditional send: a newer message exists
CODE_AUTOMATION_PAUSED: Final = "AUTOMATION_PAUSED"  # a person replied (5 min default, 1-60) / handed off
CODE_HANDOFF_NOT_PERMITTED: Final = "HANDOFF_NOT_PERMITTED"  # 403: an application hands to a person only
CODE_INVALID_REQUEST: Final = "INVALID_REQUEST"  # 400 (a malformed fencing token among others)
#: A broadcast's skip reason for a recipient whose conversation staff holds (counted in ``skippedCount``).
SKIP_CONVERSATION_HELD: Final = "CONVERSATION_HELD"
# Action approval: a gated operation (or a gated field) of an application. ``202 APPROVAL_REQUIRED`` raises
# ApprovalRequiredError; re-send the SAME request with the SAME Idempotency-Key and ``approval_id=``.
CODE_IDEMPOTENCY_KEY_REQUIRED: Final = "IDEMPOTENCY_KEY_REQUIRED"  # 400; the SDK always sends a key there
CODE_APPROVAL_INVALID: Final = "APPROVAL_INVALID"  # 403
CODE_APPROVAL_MISMATCH: Final = "APPROVAL_MISMATCH"  # 403: approved for another payload, amount or target
CODE_APPROVAL_DECLINED: Final = "APPROVAL_DECLINED"  # 403
CODE_APPROVAL_PENDING: Final = "APPROVAL_PENDING"  # 409: not decided yet
CODE_APPROVAL_EXPIRED: Final = "APPROVAL_EXPIRED"  # 409
CODE_APPROVAL_CONSUMED: Final = "APPROVAL_CONSUMED"  # 409: already spent under another key
CODE_QUEUED_PRICE_LOCKED: Final = "QUEUED_PRICE_LOCKED"  # 409: a queued campaign's price is fixed
# openBuyerConversation: the buyer may not be contacted first (409, ``details.reason``, one of
# BUYER_CONTACT_REFUSALS) or a daily first-contact limit is reached (429 + Retry-After,
# ``details.retryAfterSec``). Nothing was opened either way; the SDK never retries them (the call declares no
# Idempotency-Key).
CODE_BUYER_NOT_CONTACTABLE: Final = "BUYER_NOT_CONTACTABLE"
CODE_COLD_CONTACT_LIMIT_REACHED: Final = "COLD_CONTACT_LIMIT_REACHED"
CODE_CONTENT_NOT_FOUND: Final = "CONTENT_NOT_FOUND"  # 404: simulateSandboxInterest's contentId
E_DETAILS_REASON: Final = "reason"
#: openapi ``BuyerContactRefusal`` — why a buyer may not be contacted first (the server checks the buyer's own
#: choices first, then the window): the 409's ``details.reason`` and ``BuyerInterestSummary.contact.reason``.
#: Informational: an unknown word passes through (schemas.BuyerContactRefusal; tests pin the two equal).
BUYER_CONTACT_REFUSALS: Final = (
    "NO_RECENT_INTEREST",
    "ACTIVITY_SHARING_OFF",
    "BLOCKED",
    "MUTED",
    "PROMOTIONAL_OPT_OUT",
)
OAUTH_INVALID_TOKEN: Final = "invalid_token"  # RFC 6750, on a 401 from a resource route
#: RFC 6749 section 5.2 ``error`` of the token and revocation endpoints (openapi ``OAuthTokenError``): 400 for
#: ``invalid_request`` / ``unauthorized_client`` / ``unsupported_grant_type`` / ``invalid_scope``, 401
#: ``invalid_client``, 503 ``temporarily_unavailable`` (with ``Retry-After``; retry later).
OAUTH_TOKEN_ERRORS: Final = (
    "invalid_request",
    "invalid_client",
    "unauthorized_client",
    "unsupported_grant_type",
    "invalid_scope",
    "temporarily_unavailable",
)
CODE_RATE_LIMIT_EXCEEDED: Final = "RATE_LIMIT_EXCEEDED"  # 429 from the request limiters
CODE_TOO_MANY_MESSAGES: Final = "TOO_MANY_MESSAGES"  # 429 from the direct-message send limits
#: 429 ``details.level`` — which limit refused: the 429 code stays ``TOO_MANY_MESSAGES`` /
#: ``RATE_LIMIT_EXCEEDED`` and the level says whose quota it was. Infrastructure quotas scale with the agency
#: and are set in platform settings: a 429 is temporary — wait ``Retry-After`` and carry on. Informational:
#: :attr:`~evva_partner.errors.RateLimitedError.level` passes any word through.
# openapi RateLimitError.details.level: the same six words (schemas.RateLimitErrorDetailsLevel;
# tests/test_operations.py pins the two equal).
E_DETAILS_LEVEL: Final = "level"
E_DETAILS_RETRY_AFTER_SEC: Final = "retryAfterSec"
RATE_LIMIT_LEVELS: Final = ("conversation", "sender", "creator", "application", "agency", "platform")

# ── Durable events ─────────────────────────────────────────────────────────────────────────────────

# asyncapi `IntegrationEvent`: eventId (opaque; THE dedupe key), type, schemaVersion 1, occurredAt
#   (informational, not an order), publishedAt, applicationId, agencyId, creatorId, conversationId,
#   correlationId, cursor (opaque string), data. No global sequence: the feed's order is its own
#   (deterministic); webhooks promise none.

EV_EVENT_ID: Final = "eventId"
EV_TYPE: Final = "type"
EV_SCHEMA_VERSION: Final = "schemaVersion"
EV_OCCURRED_AT: Final = "occurredAt"
EV_PUBLISHED_AT: Final = "publishedAt"
EV_APPLICATION_ID: Final = "applicationId"
EV_AGENCY_ID: Final = "agencyId"
EV_CREATOR_ID: Final = "creatorId"
EV_CONVERSATION_ID: Final = "conversationId"
EV_CORRELATION_ID: Final = "correlationId"
EV_CURSOR: Final = "cursor"
EV_DATA: Final = "data"

#: Every asyncapi ``IntegrationEventType`` (47 in asyncapi 1.6.0), in the document's order — GENERATED from
#: asyncapi.yaml (``_generated/spec.py``), so an event the server adds reaches the SDK with a regeneration
#: (every asyncapi event is covered). Unknown types are still delivered as-is: the envelope is additive.
EVENT_TYPES: Final[tuple[str, ...]] = _ASYNCAPI_EVENT_TYPES
#: Event type -> the asyncapi schema (``evva_partner.schemas``) of its ``data``, where asyncapi types one.
EVENT_DATA_SCHEMAS: Final[Mapping[str, str]] = MappingProxyType(dict(_EVENT_DATA_SCHEMAS))

#: The reading application's pairwise buyer pseudonym — on REST (``buyerRef``, ``senderBuyerRef``),
#: in every creator event's ``data.buyerRef``, realtime and webhooks alike (``buyer.interest``,
#: ``subscriber.*`` and ``comment.*`` carry it even when there is no conversation); stable per (application,
#: creator, buyer), never a global id. Opaque: compare it, never parse it. The same value names the buyer in
#: the buyer-interest operations (``{buyerRef}``).
EV_BUYER_REF: Final = "buyerRef"
BUYER_REF_PATTERN: Final = re.compile(r"^buyer_[A-Za-z0-9_-]{22}$")

#: ``buyer.interest`` (scope ``read:buyer_interest``): a buyer showed interest in the creator. ``data`` =
#: {signal, contentId: str | None, buyerRef: str | None, sandbox?: true}; the envelope's ``conversationId``
#: is ``None`` and its ``occurredAt`` / ``publishedAt`` are rounded down to the start of the UTC hour. At most
#: 20 per buyer, creator and UTC day reach an application (the buyer-interest summary still counts the rest).
EVENT_BUYER_INTEREST: Final = "buyer.interest"
EV_SIGNAL: Final = "signal"
EV_CONTENT_ID: Final = "contentId"
EV_SANDBOX: Final = "sandbox"
#: openapi ``BuyerInterestSignal`` — what the buyer did (``creator_saved`` is reserved: nothing produces it
#: yet). Open: ignore a word you do not know, new signals can be added within v1 (schemas.BuyerInterestSignal;
#: tests pin the two equal).
BUYER_INTEREST_SIGNALS: Final = (
    "profile_viewed",
    "followed",
    "unfollowed",
    "content_liked",
    "comment_liked",
    "content_saved",
    "creator_saved",
    "commented",
)
#: The signals about one of the creator's posts: simulateSandboxInterest requires ``contentId`` for them.
BUYER_INTEREST_CONTENT_SIGNALS: Final = ("content_liked", "content_saved")

#: A message's REAL status, in the REST DTO's own words: ``receipt`` sent | delivered | read (the fan
#: client's delivery ACK / read watermark, never a realtime publish) and ``paid.purchased`` (the commerce
#: fact; an application can never set it). The same four words name the events ``message.sent``,
#: ``message.delivered``, ``message.read`` and ``ppv.purchased``.
MESSAGE_STATUSES: Final = ("sent", "delivered", "read", "purchased")
MESSAGE_STATUS_EVENTS: Final[Mapping[str, str]] = MappingProxyType(
    {
        "message.sent": "sent",
        "message.delivered": "delivered",
        "message.read": "read",
        "ppv.purchased": "purchased",
    }
)

# ── Realtime (mirror of the EXISTING protocol; see module docstring for the sources) ───────────────

REALTIME_PATH: Final = "/realtime"  # the server's default realtime path; no query string is ever accepted
REALTIME_PROTOCOL_VERSION: Final = 1

FRAME_TYPES: Final = (
    "hello",
    "welcome",
    "subscribe",
    "subscribed",
    "unsubscribe",
    "unsubscribed",
    "event",
    "error",
    "ping",
    "pong",
    "ack",
)
CLIENT_FRAME_TYPES: Final = ("hello", "subscribe", "unsubscribe", "ping", "ack")
SERVER_FRAME_TYPES: Final = ("welcome", "subscribed", "unsubscribed", "event", "error", "pong")

FRAME_ID_PATTERN: Final = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
CANONICAL_INSTANT_PATTERN: Final = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$")

REALTIME_ERROR_CODES: Final = (
    "INVALID_FRAME",
    "SUBSCRIPTION_LIMIT_EXCEEDED",
    "UNSUPPORTED_PROTOCOL_VERSION",
    "UNAUTHENTICATED",
    "INTERNAL_ERROR",
    "SESSION_REVOKED",
    "RESUME_REJECTED",
    "ACK_INVALID",
    # The server dropped a held channel after re-checking its grant. realtime/client.py acts on it the way
    # the browser realtime client and the TypeScript and Go SDKs do.
    "SUBSCRIPTION_REVOKED",
)

#: The server's WebSocket close codes.
WS_CLOSE_CODES: Final = {
    "CLIENT_CLOSED": 1000,
    "SERVER_SHUTDOWN": 1001,
    "PROTOCOL_VIOLATION": 4400,
    "UNAUTHENTICATED": 4401,
    "PROTOCOL_VERSION_UNSUPPORTED": 4406,
    "HANDSHAKE_TIMEOUT": 4408,
    "FRAME_TOO_LARGE": 4413,
    "CONNECTION_LIFETIME_EXCEEDED": 4440,
    "CONNECTION_TOO_SLOW": 4429,
    "INTERNAL_ERROR": 4500,
}
#: Close codes that cannot succeed by retrying the same inputs. 4401 is special-cased by the SDK: exactly
#: one reconnect with a fresh token, then fatal.
#: 4413 (FRAME_TOO_LARGE) is non-retryable too: the server's close-reason contract says so, and the
#: TypeScript SDK treats it as fatal; only the browser client retries it.
NON_RETRYABLE_CLOSE_CODES: Final = frozenset({4400, 4401, 4406, 4413})

#: Server defaults the client must respect (the browser realtime client mirrors them too).
DEFAULT_MAX_FRAME_BYTES: Final = 65_536
DEFAULT_HANDSHAKE_TIMEOUT_SECONDS: Final = 5.0
DEFAULT_MAX_CHANNELS_PER_FRAME: Final = 32
DEFAULT_MAX_RESUME_CURSORS: Final = 128
DEFAULT_MAX_CONNECTION_LIFETIME_SECONDS: Final = 3_600.0
#: Browser client cadence: a ping every 25 s; the server drops a peer after one missed WS pong.
DEFAULT_HEARTBEAT_INTERVAL_SECONDS: Final = 25.0
#: Browser client backoff: full jitter over ``500 ms * 2^n``, capped at 30 s.
DEFAULT_RECONNECT_BASE_SECONDS: Final = 0.5
DEFAULT_RECONNECT_MAX_SECONDS: Final = 30.0

SEQ_NONE: Final = 0
SEQ_FIRST: Final = 1

#: hello payload keys (asyncapi HelloPayload): the server picks the application branch from the
#: explicit ``principal: "application"``, never from the shape of the token.
HELLO_CREDENTIAL: Final = "credential"
HELLO_PRINCIPAL: Final = "principal"
HELLO_RESUME: Final = "resume"
PRINCIPAL_APPLICATION: Final = "application"

#: The application channel, one per application (asyncapi ``partnerApplication``): it carries the
#: ``IntegrationEvent`` envelope v1. ``applicationId`` is the application's public id, a CUID or UUID — the
#: server's channel grammar accepts nothing else — and is NOT the OAuth ``client_id``, which is a separate
#: opaque string.
APPLICATION_CHANNEL_TEMPLATE: Final = "partner:application:{application_id}"
MAX_CHANNEL_REF_LENGTH: Final = 128

RESUME_REJECTIONS: Final = ("unknown_token", "identity_mismatch", "revoked", "malformed")
#: asyncapi ``ResumeRequest.cursors[].cursor`` (1.3.0): the feed cursor of the last event handled on the
#: application channel; the server replays the journal after it (realtime/client.py rule 11).
RESUME_FEED_CURSOR: Final = "cursor"
RESUME_CURSOR_PATTERN: Final = re.compile(r"^[A-Za-z0-9._~-]{1,512}$")

#: The server's CUID / UUID grammar (the browser realtime client mirrors it).
CUID_PATTERN: Final = re.compile(r"^c[a-z0-9]{24}$")
UUID_PATTERN: Final = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$", re.IGNORECASE
)

# ── Webhooks (Standard Webhooks) ───────────────────────────────────────────────────────────────────

WEBHOOK_ID_HEADER: Final = "webhook-id"
WEBHOOK_TIMESTAMP_HEADER: Final = "webhook-timestamp"
WEBHOOK_SIGNATURE_HEADER: Final = "webhook-signature"
WEBHOOK_SECRET_PREFIX: Final = "whsec_"
WEBHOOK_SIGNATURE_VERSION: Final = "v1"
WEBHOOK_TOLERANCE_SECONDS: Final = 300
#: The manifest's name for the scheme; asyncapi.yaml ``StandardWebhookHeaders`` describes it.
WEBHOOK_SCHEME: Final = "standard-webhooks-v1"
#: Shared grammar of every official SDK, pinned by the shared webhook test vectors: after trimming
#: surrounding whitespace, 1-12 ASCII digits (no sign, separator, fraction or milliseconds).
WEBHOOK_TIMESTAMP_PATTERN: Final = re.compile(r"^[0-9]{1,12}$")
#: A signing key shorter than this is refused (the same bound in every SDK).
WEBHOOK_MIN_SECRET_BYTES: Final = 16


def application_channel(application_id: str) -> str:
    """The realtime channel of one application (``partner:application:<applicationId>``).

    ``application_id`` is the application's public id (CUID or UUID, ``applicationId`` from ``/app/me``),
    never the OAuth ``client_id``.
    """
    if not isinstance(application_id, str) or not (
        CUID_PATTERN.match(application_id) or UUID_PATTERN.match(application_id)
    ):
        raise ValueError("application_id must be the application's public id (CUID or UUID), not client_id")
    channel = APPLICATION_CHANNEL_TEMPLATE.format(application_id=application_id)
    if len(channel) > MAX_CHANNEL_REF_LENGTH:
        raise ValueError(f"channel exceeds {MAX_CHANNEL_REF_LENGTH} characters")
    return channel


# ── The operation table and the contract manifest ────────────────────────────────────────────────

STATUS_SERVED: Final = "SERVED"
STATUS_PROPOSED: Final = "PROPOSED"


@dataclass(frozen=True)
class Operation:
    """One Partner API operation this SDK calls.

    ``status`` describes the APPLICATION principal (not Hub staff sessions): ``SERVED`` when the OpenAPI
    document opens the operation to applications (``existing`` / ``conditional`` / ``exposed``),
    ``PROPOSED`` when it does not yet (``proposed``).
    """

    operation_id: str
    method: str
    #: ``str.format`` template with snake_case placeholders; the manifest publishes the OpenAPI
    #: ``{camelCase}`` form.
    path: str
    status: str = STATUS_PROPOSED
    #: The OpenAPI path as the spec spells it (the manifest's ``path``); derived from ``path`` when not given.
    wire_path: str = ""

    @property
    def openapi_path(self) -> str:
        return self.wire_path or openapi_path(self.path)


def _operation(spec: OperationSpec) -> Operation:
    status = STATUS_SERVED if spec.access in SERVED_ACCESS else STATUS_PROPOSED
    return Operation(spec.operation_id, spec.method, spec.template, status, spec.path)


#: Every operation the SDK calls, keyed by the OpenAPI ``operationId`` — GENERATED from the public API
#: description (``_generated/spec.py``): every operation it lists, all of them covered and nothing else.
#: ``_ops`` and ``auth`` take
#: method AND path from here — nothing else spells them — and ``contract-manifest.json`` is generated from it
#: (:func:`manifest`). The manifest is checked automatically against openapi.yaml, asyncapi.yaml and the
#: TypeScript, Go and PHP manifests, so the four official SDKs stay at functional parity with the specs.
OPERATIONS: Final[Mapping[str, Operation]] = MappingProxyType(
    {spec.operation_id: _operation(spec) for spec in OPERATION_SPECS}
)
#: The full generated description of each operation (parameters, body, idempotency, success statuses, scopes).
OPERATION_SPECS_BY_ID: Final[Mapping[str, OperationSpec]] = MappingProxyType(
    {spec.operation_id: spec for spec in OPERATION_SPECS}
)

MANIFEST_SDK: Final = "python"


def _camel(name: str) -> str:
    head, *rest = name.split("_")
    return head + "".join(part[:1].upper() + part[1:] for part in rest)


def openapi_path(template: str) -> str:
    """``/accounts/{creator_id}`` -> ``/accounts/{creatorId}`` (the OpenAPI parameter names)."""
    return re.sub(r"\{([a-z][a-z0-9_]*)\}", lambda m: "{" + _camel(m.group(1)) + "}", template)


def manifest() -> dict[str, Any]:
    """The manifest of THIS SDK, computed from the tables above — ``contract-manifest.json`` must equal it.

    Same shape in every official SDK (TypeScript, Python, Go, PHP), identical apart from ``sdk``/``version``;
    lists
    are sorted (operations by ``operationId``, the rest by value) so the four files diff cleanly.
    """
    return {
        "sdk": MANIFEST_SDK,
        "version": __version__,
        "operations": [
            {
                "operationId": op.operation_id,
                "method": op.method,
                "path": op.openapi_path,
                "status": op.status,
            }
            for op in sorted(OPERATIONS.values(), key=lambda op: op.operation_id)
        ],
        "events": [{"name": name} for name in sorted(EVENT_TYPES)],
        "realtime": {
            "channels": [openapi_path(APPLICATION_CHANNEL_TEMPLATE)],
            "frameTypes": sorted(CLIENT_FRAME_TYPES + SERVER_FRAME_TYPES),
        },
        "webhooks": {"scheme": WEBHOOK_SCHEME},
    }
