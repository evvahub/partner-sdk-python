"""Typed errors.

Every error the SDK raises derives from :class:`EvvaError`. API errors carry the server's envelope
``{code, error, details?, requestId}`` as attributes, so a caller can branch on ``code`` and
quote ``request_id`` to support without parsing a message.

Hierarchy::

    EvvaError
    ├── ConfigurationError            the SDK was configured incorrectly (never retried)
    ├── NetworkError                  no HTTP response: DNS, connect, TLS, read timeout
    ├── ApiError                      an HTTP response with a non-2xx status
    │   ├── BadRequestError           400 / 422
    │   ├── AuthError                 401, and every token-endpoint refusal (RFC 6749 ``error``)
    │   ├── PermissionDeniedError     403 (the spec's "PermissionError"; renamed so it does not shadow
    │   │                             Python's built-in ``PermissionError``)
    │   ├── NotFoundError             404
    │   ├── ConflictError             409 (``reason``: ``details.reason``, e.g. BUYER_NOT_CONTACTABLE's)
    │   │   ├── IdempotencyConflictError   409 IDEMPOTENCY_KEY_REUSED / IDEMPOTENCY_IN_PROGRESS
    │   │   ├── LeaseHeldError             409 LEASE_HELD (``retry_after``)
    │   │   ├── StaleFencingTokenError     409 STALE_FENCING_TOKEN
    │   │   ├── ConversationAdvancedError  409 CONVERSATION_ADVANCED
    │   │   └── AutomationPausedError      409 AUTOMATION_PAUSED (``retry_after``; never retried)
    │   ├── CursorExpiredError        410 CURSOR_EXPIRED (durable feed)
    │   ├── WebhooksMovedError        410 WEBHOOKS_MOVED (the deprecated legacy webhook registration)
    │   ├── RateLimitedError          429 (``retry_after`` in seconds when the server sent one)
    │   └── ServerError               5xx
    ├── UploadError                   the media upload flow could not complete
    ├── LeaseLostError                a held conversation lease is gone (``reason``)
    ├── RealtimeError                 the realtime connection failed in a way retrying cannot fix
    └── WebhookVerificationError      a webhook did not verify (always reject the request)
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from . import contract


class EvvaError(Exception):
    """Base class for everything the SDK raises."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class ConfigurationError(EvvaError):
    """The SDK was given an invalid configuration (bad key, bad URL, missing dependency)."""


class NetworkError(EvvaError):
    """No HTTP response was received (connection, TLS, DNS or timeout)."""

    def __init__(self, message: str, *, request_id: str | None = None, timeout: bool = False) -> None:
        super().__init__(message)
        self.request_id = request_id
        self.timeout = timeout


class ApiError(EvvaError):
    """The API answered with a non-2xx status."""

    def __init__(
        self,
        message: str,
        *,
        status: int,
        code: str | None = None,
        request_id: str | None = None,
        details: Any = None,
        retry_after: float | None = None,
        body: Any = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.request_id = request_id
        self.details = details
        self.retry_after = retry_after
        self.body = body

    def __str__(self) -> str:
        parts = [f"{self.status}"]
        if self.code:
            parts.append(self.code)
        parts.append(self.message)
        if self.request_id:
            parts.append(f"(requestId={self.request_id})")
        return " ".join(parts)


class ApprovalRequiredError(ApiError):
    """``202 APPROVAL_REQUIRED`` (action approval): the call was NOT executed.

    A human must approve it first (PPV or another price-bearing call over the agency's limit, ``money:*``,
    ``delete:*``, fulfilment). Re-send the same call with ``approval_id=`` (header ``Partner-Approval-Id``)
    once it is approved. Raised although the status is 2xx, so a call that did nothing can never pass for a
    success. The TypeScript ``ApprovalRequiredError`` and Go ``*ApprovalRequiredError`` carry the same
    contract.
    """

    def __init__(
        self, message: str, *, approval_id: str, idempotency_key: str | None = None, **kwargs: Any
    ) -> None:
        super().__init__(message, **kwargs)
        self.approval_id = approval_id
        #: The ``Idempotency-Key`` the refused call was sent with (yours, or the one the SDK generated): the
        #: approved re-send goes out under this SAME key together with ``approval_id=`` — the approval binds
        #: that request (openapi ``ActionIdempotencyKey`` / ``PartnerApprovalId``). ``None`` when the call
        #: carried no key.
        self.idempotency_key = idempotency_key
        body = self.body if isinstance(self.body, Mapping) else {}
        #: openapi ``ApprovalRequired``: ``status`` (``PENDING``, … — the request's EFFECTIVE status),
        #: ``reason`` (``NO_POLICY`` | ``POLICY_REQUIRES_APPROVAL`` | ``LIMIT_EXCEEDED``) and ``expiresAt``
        #: (24 h by default). The application learns the decision from the feed
        #: (``approval.decided``) and re-sends the SAME call with ``approval_id=`` — the approval binds that
        #: exact payload and is spent once.
        self.approval_status: str | None = _opt_str(body.get("status"))
        self.reason: str | None = _opt_str(body.get("reason"))
        self.expires_at: str | None = _opt_str(body.get("expiresAt"))


def _opt_str(value: object) -> str | None:
    return value if isinstance(value, str) and value else None


def approval_required(
    status: int, body: Any, *, request_id: str | None, idempotency_key: str | None = None
) -> ApprovalRequiredError | None:
    """The typed error for ``202 {code: APPROVAL_REQUIRED, approvalId}``; ``None`` for any other answer."""
    if status != 202 or not isinstance(body, Mapping):
        return None
    approval_id = body.get("approvalId")
    if body.get(contract.E_CODE) != contract.CODE_APPROVAL_REQUIRED or not isinstance(approval_id, str):
        return None
    message = body.get(contract.E_MESSAGE)
    body_request_id = body.get(contract.E_REQUEST_ID)
    return ApprovalRequiredError(
        message if isinstance(message, str) else "approval required",
        approval_id=approval_id,
        idempotency_key=idempotency_key,
        status=202,
        code=contract.CODE_APPROVAL_REQUIRED,
        request_id=body_request_id if isinstance(body_request_id, str) else request_id,
        details=body.get(contract.E_DETAILS),
        body=body,
    )


class BadRequestError(ApiError):
    """400 / 422: the request was refused as invalid. Not retried."""


class AuthError(ApiError):
    """401, or a refusal from the token endpoint (``code`` is the RFC 6749 ``error``)."""


class PermissionDeniedError(ApiError):
    """403: authenticated, but not allowed (scope, grant, consent, suspension, or an operation that is not
    open to applications)."""


class NotFoundError(ApiError):
    """404: the resource does not exist or is not visible to this application."""


class ConflictError(ApiError):
    """409: the request conflicts with current state (stale lease, conditional send, ...).

    ``openBuyerConversation``'s ``409 BUYER_NOT_CONTACTABLE`` (the buyer may not be contacted first; nothing
    was opened) is a plain ``ConflictError`` — the four official SDKs raise the same error kind for it — whose
    :attr:`reason` says why.
    """

    @property
    def reason(self) -> str | None:
        """``details.reason`` of the 409, when the API sends one: for ``BUYER_NOT_CONTACTABLE`` one of
        ``contract.BUYER_CONTACT_REFUSALS`` (``NO_RECENT_INTEREST``, ``ACTIVITY_SHARING_OFF``, ``BLOCKED``,
        ``MUTED``, ``PROMOTIONAL_OPT_OUT``; any other word passes through), else ``None``."""
        details = self.details
        value = details.get(contract.E_DETAILS_REASON) if isinstance(details, Mapping) else None
        return value if isinstance(value, str) and value else None


class IdempotencyConflictError(ConflictError):
    """409 with ``IDEMPOTENCY_KEY_REUSED`` (same key, different request) or ``IDEMPOTENCY_IN_PROGRESS``."""


class LeaseHeldError(ConflictError):
    """409 ``LEASE_HELD``: the conversation is leased and this write may not go in — another holder (staff
    included) leases it, or the write came without the live lease's current fencing token (the holder's own
    other instance too). ``retry_after`` is the lease's time left, when given. Under a lease this client
    holds, the client attaches the token itself (``contract.LEASE_FENCED_OPERATIONS``)."""


class StaleFencingTokenError(ConflictError):
    """409 ``STALE_FENCING_TOKEN``: the token is not the live lease's current one (taken over, lapsed,
    re-acquired)."""


class ConversationAdvancedError(ConflictError):
    """409 ``CONVERSATION_ADVANCED``: the conditional send's ``expected_last_message_id`` is no longer
    newest."""


class AutomationPausedError(ConflictError):
    """409 ``AUTOMATION_PAUSED``: a person replied or was handed the conversation.

    A staff member's reply (a takeover by sending included) pauses every application, automated or operator
    (5 min by default, 1-60 min per agency; ``retry_after`` = the pause's end); a handoff to a person that a
    person has taken up holds it with no ``retry_after`` until staff hands the conversation back. The SDK
    NEVER retries it — come back later or leave the conversation to the person.
    """


class CursorExpiredError(ApiError):
    """410 ``CURSOR_EXPIRED``: the feed cursor is older than the retention window. Resync required."""


class WebhooksMovedError(ApiError):
    """410 ``WEBHOOKS_MOVED``: the deprecated legacy webhook registration registers nothing.

    Webhook endpoints belong to an application's configuration and are managed by agency staff in the Partner
    Hub; an application only RECEIVES deliveries (:class:`~evva_partner.webhooks.WebhookHandler`). Not
    retried.
    """


class RateLimitedError(ApiError):
    """429: slow down. ``retry_after`` is the server's ``Retry-After`` in seconds, when present.

    ``code`` says which family refused (``RATE_LIMIT_EXCEEDED`` the request limiters, ``TOO_MANY_MESSAGES``
    the DM send limits, ``COLD_CONTACT_LIMIT_REACHED`` a daily first-contact limit of
    ``openBuyerConversation`` — nothing was opened, and that call is never retried) and :attr:`level` whose
    quota it was (``details.level``: ``conversation``, ``sender``, ``creator``, ``application``, ``agency``,
    ``platform``). Quotas scale with the agency and are set in
    platform settings: a 429 is temporary, never a block — the SDK retries safe and keyed calls after
    ``Retry-After`` by itself; an exhausted retry budget surfaces here.
    """

    @property
    def level(self) -> str | None:
        """``details.level`` of the 429 (any word passes through; ``contract.RATE_LIMIT_LEVELS`` lists
        today's)."""
        details = self.details
        value = details.get(contract.E_DETAILS_LEVEL) if isinstance(details, Mapping) else None
        return value if isinstance(value, str) and value else None


class ServerError(ApiError):
    """5xx: the server failed. Safe requests are retried automatically before this is raised."""


class UploadError(EvvaError):
    """The create -> PUT -> finalize upload flow could not complete."""


class LeaseLostError(EvvaError):
    """A lease held by ``Leases.hold`` is gone: a renewal answered 409, a write under its token was refused
    ``409 STALE_FENCING_TOKEN`` / ``LEASE_HELD``, its ``lease.lost`` event was observed, or it lapsed while
    renewals kept failing. ``reason``: ``STALE_FENCING_TOKEN``, ``LEASE_HELD``, ``TAKEN_OVER``,
    ``HUMAN_REPLIED``, ``EXPIRED``, ... Raised locally for every later write under that hold (nothing is
    sent), and no release is sent for it.
    """

    def __init__(self, conversation_id: str, reason: str) -> None:
        super().__init__(f"conversation lease lost ({reason})")
        self.conversation_id = conversation_id
        self.reason = reason


class RealtimeError(EvvaError):
    """The realtime connection failed in a way that retrying with the same inputs cannot fix."""

    def __init__(self, message: str, *, close_code: int | None = None, code: str | None = None) -> None:
        super().__init__(message)
        self.close_code = close_code
        self.code = code


class WebhookVerificationError(EvvaError):
    """The webhook did not verify. Do not process it; answer ``WEBHOOK_RESPONSE_STATUS[reason]``.

    401 for the signature or timestamp, 400 for a malformed body, 500 for your own unusable secret —
    :class:`~evva_partner.webhooks.WebhookHandler` does.

    ``reason`` is one of the SHARED refusal codes every official SDK reports (``missing_headers``,
    ``invalid_timestamp``, ``timestamp_too_old``, ``timestamp_too_new``, ``invalid_secret``,
    ``no_matching_signature``, ``invalid_payload``) — pinned by the shared webhook test vectors (TypeScript
    ``WebhookVerificationError.reason``, Go ``ErrWebhook*``).
    """

    def __init__(self, message: str, *, reason: str = "no_matching_signature") -> None:
        super().__init__(message)
        self.reason = reason


_COORDINATION_ERRORS: dict[str, type[ConflictError]] = {
    contract.CODE_LEASE_HELD: LeaseHeldError,
    contract.CODE_STALE_FENCING_TOKEN: StaleFencingTokenError,
    contract.CODE_CONVERSATION_ADVANCED: ConversationAdvancedError,
    contract.CODE_AUTOMATION_PAUSED: AutomationPausedError,
}


def _status_class(status: int, code: str | None) -> type[ApiError]:
    if status == 401:
        return AuthError
    if status == 403:
        return PermissionDeniedError
    if status == 404:
        return NotFoundError
    if status == 409:
        if code in (contract.CODE_IDEMPOTENCY_KEY_REUSED, contract.CODE_IDEMPOTENCY_IN_PROGRESS):
            return IdempotencyConflictError
        return _COORDINATION_ERRORS.get(code or "", ConflictError)
    if status == 410 and code == contract.CODE_CURSOR_EXPIRED:
        return CursorExpiredError
    if status == 410 and code == contract.CODE_WEBHOOKS_MOVED:
        return WebhooksMovedError
    if status == 429:
        return RateLimitedError
    if status >= 500:
        return ServerError
    if status in (400, 422):
        return BadRequestError
    return ApiError


def error_from_response(
    status: int,
    body: Any,
    *,
    header_request_id: str | None,
    retry_after: float | None,
    token_endpoint: bool = False,
) -> ApiError:
    """Build the typed error for a non-2xx response.

    Reads the platform envelope ``{code, error, details?, requestId}``; for the token endpoint (or any body
    shaped like RFC 6749 ``{error, error_description}``) the OAuth ``error`` becomes ``code``.
    """
    code: str | None = None
    message: str | None = None
    details: Any = None
    request_id = header_request_id
    if isinstance(body, Mapping):
        raw_code = body.get(contract.E_CODE)
        raw_error = body.get(contract.E_MESSAGE)
        if isinstance(raw_code, str):
            code = raw_code
            if isinstance(raw_error, str):
                message = raw_error
        elif isinstance(raw_error, str):
            # RFC 6749 section 5.2 / RFC 6750 section 3: `error` is the machine code, `error_description`
            # the text.
            code = raw_error
            description = body.get(contract.E_OAUTH_DESCRIPTION)
            message = description if isinstance(description, str) else raw_error
        details = body.get(contract.E_DETAILS)
        raw_request_id = body.get(contract.E_REQUEST_ID)
        if isinstance(raw_request_id, str) and raw_request_id:
            request_id = raw_request_id
    if message is None:
        message = f"HTTP {status}"
    # Decision: on the token endpoint 400 (invalid_scope, invalid_grant, unsupported_grant_type ...) and
    # 401 (invalid_client) are both authentication failures to the caller, so both are AuthError.
    # openapi `Error`: the body's `requestId` equals the X-Request-Id response header; the header is the
    #   fallback for a body without one (an RFC 6749 token-endpoint refusal).
    cls: type[ApiError] = (
        AuthError if token_endpoint and status in (400, 401) else _status_class(status, code)
    )
    return cls(
        message,
        status=status,
        code=code,
        request_id=request_id,
        details=details,
        retry_after=retry_after,
        body=body,
    )
