"""EVVA Partner SDK for Python — server-side access to the EVVA Partner Integration Platform.

Start with :class:`EvvaPartnerClient` (sync) or :class:`AsyncEvvaPartnerClient` (asyncio). Events arrive
through :class:`FeedConsumer` / :class:`AsyncFeedConsumer` (durable), :class:`RealtimeClient` (low
latency) or both at once through :class:`PartnerEventStream`; webhooks are verified with
:func:`verify_webhook` and received with :class:`WebhookHandler` / :class:`AsyncWebhookHandler`
(deduplicated on ``event_id``).

Every application operation of openapi.yaml is ``client.operations.<snake_case(operationId)>`` (generated,
typed with :mod:`evva_partner.schemas`); endpoints, fields and protocol constants live in
:mod:`evva_partner.contract`.
"""

from . import contract, schemas
from ._common import UploadResult
from ._generated.operations import AsyncOperations, Operations
from ._ops import bulk_item_idempotency_key
from ._version import __version__
from .async_client import AsyncEvvaPartnerClient
from .auth import (
    AccessToken,
    AsyncTokenManager,
    ClientAuthentication,
    ClientSecretBasic,
    ClientSecretPost,
    PrivateKeyJwt,
    TokenManager,
)
from .client import EvvaPartnerClient
from .errors import (
    ApiError,
    ApprovalRequiredError,
    AuthError,
    AutomationPausedError,
    BadRequestError,
    ConfigurationError,
    ConflictError,
    ConversationAdvancedError,
    CursorExpiredError,
    EvvaError,
    IdempotencyConflictError,
    LeaseHeldError,
    LeaseLostError,
    NetworkError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitedError,
    RealtimeError,
    ServerError,
    StaleFencingTokenError,
    UploadError,
    WebhooksMovedError,
    WebhookVerificationError,
)
from .events import (
    AsyncCheckpointStore,
    AsyncDedupStore,
    AsyncFeedConsumer,
    CheckpointStore,
    DedupStore,
    Event,
    FeedConsumer,
    InMemoryCheckpointStore,
    InMemoryDedupStore,
    PartnerEventStream,
    SQLiteStore,
    parse_event,
    stop_on_signals,
)
from .leases import HeldLease, lease_ttl_seconds
from .models import (
    application_id_of,
    buyer_interest_of,
    contact_refusal_of,
    is_buyer_ref,
    message_status_of,
    status_of_event,
)
from .pagination import AsyncOffsetPaginator, AsyncPaginator, OffsetPaginator, Page, Paginator
from .polling import PollTimeoutError, async_wait_for, wait_for
from .realtime import RealtimeClient, RealtimeEvent, Resync
from .redaction import Secret, redact_headers, redact_text
from .retry import RetryPolicy
from .webhooks import (
    WEBHOOK_RESPONSE_STATUS,
    AsyncWebhookHandler,
    WebhookHandler,
    WebhookResult,
    verify_signature,
    verify_webhook,
)

__all__ = [
    "WEBHOOK_RESPONSE_STATUS",
    "AccessToken",
    "ApiError",
    "ApprovalRequiredError",
    "AsyncCheckpointStore",
    "AsyncDedupStore",
    "AsyncEvvaPartnerClient",
    "AsyncFeedConsumer",
    "AsyncOffsetPaginator",
    "AsyncOperations",
    "AsyncPaginator",
    "AsyncTokenManager",
    "AsyncWebhookHandler",
    "AuthError",
    "AutomationPausedError",
    "BadRequestError",
    "CheckpointStore",
    "ClientAuthentication",
    "ClientSecretBasic",
    "ClientSecretPost",
    "ConfigurationError",
    "ConflictError",
    "ConversationAdvancedError",
    "CursorExpiredError",
    "DedupStore",
    "Event",
    "EvvaError",
    "EvvaPartnerClient",
    "FeedConsumer",
    "HeldLease",
    "IdempotencyConflictError",
    "InMemoryCheckpointStore",
    "InMemoryDedupStore",
    "LeaseHeldError",
    "LeaseLostError",
    "NetworkError",
    "NotFoundError",
    "OffsetPaginator",
    "Operations",
    "Page",
    "Paginator",
    "PartnerEventStream",
    "PermissionDeniedError",
    "PollTimeoutError",
    "PrivateKeyJwt",
    "RateLimitedError",
    "RealtimeClient",
    "RealtimeError",
    "RealtimeEvent",
    "Resync",
    "RetryPolicy",
    "SQLiteStore",
    "Secret",
    "ServerError",
    "StaleFencingTokenError",
    "TokenManager",
    "UploadError",
    "UploadResult",
    "WebhookHandler",
    "WebhookResult",
    "WebhookVerificationError",
    "WebhooksMovedError",
    "__version__",
    "application_id_of",
    "async_wait_for",
    "bulk_item_idempotency_key",
    "buyer_interest_of",
    "contact_refusal_of",
    "contract",
    "is_buyer_ref",
    "lease_ttl_seconds",
    "message_status_of",
    "parse_event",
    "redact_headers",
    "redact_text",
    "schemas",
    "status_of_event",
    "stop_on_signals",
    "verify_signature",
    "verify_webhook",
    "wait_for",
]
