"""Request builders for every operation: pure functions from arguments to an :class:`Op`.

Both clients execute the same ``Op``s, so the sync and the async surface cannot drift in what they send.
Paths, parameter and field names come from :mod:`evva_partner.contract` only; the METHOD and PATH of every
operation come from ``contract.OPERATIONS`` through :func:`_op`, so the manifest generated from that table is
what
the SDK sends (tests/test_contract_manifest.py checks that every table entry is used here or in ``auth``).
"""

from __future__ import annotations

import base64
import hashlib
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, date, datetime
from typing import Any
from urllib.parse import quote

from . import contract
from ._opspec import query_value

Params = dict[str, str]


@dataclass(frozen=True)
class Op:
    method: str
    path: str
    params: Params | None = None
    json: Any = None
    mutation: bool = False
    #: The spec declares ``Idempotency-Key``: the call gets one (the caller's or an auto-generated UUID v4)
    #: and is retried within the policy. Without it a mutation is attempted once.
    idempotent: bool = False
    operation_id: str = ""
    #: The raw (unencoded) path ids, for the lease token lookup.
    ids: Mapping[str, str | int] = field(default_factory=dict, compare=False)


def _nonempty(name: str, value: object) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{name} must be a non-empty string")
    return value


def _id(name: str, value: str | int) -> str:
    """One path segment, percent-encoded: a non-empty string, or an integer (a path parameter the spec types
    ``integer``, e.g. ``getAiWorkflowRevision``'s ``revision``) in decimal."""
    if isinstance(value, int) and not isinstance(value, bool):
        return str(value)
    return quote(_nonempty(name, value), safe="")


def path(template: str, **ids: str | int) -> str:
    return template.format(**{k: _id(k, v) for k, v in ids.items()})


def _op(operation_id: str, *, params: Params | None = None, json: Any = None, **ids: str | int) -> Op:
    """The request of one ``contract.OPERATIONS`` entry. Every non-safe method is a mutation
    (Idempotency-Key)."""
    operation = contract.OPERATIONS[operation_id]
    spec = contract.OPERATION_SPECS_BY_ID[operation_id]
    if spec.body is None:
        # An operation without a request body sends none (e.g. `markConversationRead` has no body).
        if json not in (None, {}):
            raise ValueError(f"{operation_id} takes no request body")
        json = None
    return Op(
        operation.method,
        path(operation.path, **ids),
        params,
        json,
        mutation=operation.method not in ("GET", "HEAD", "OPTIONS"),
        idempotent=spec.idempotency is not None,
        operation_id=operation_id,
        ids=dict(ids),
    )


TokenFor = Callable[[str, str], "str | None"]


def with_lease_tokens(op: Op, token_for: TokenFor) -> Op:
    """``op`` with the CURRENT fencing token of each lease this client holds on a conversation it writes to.

    Applies to :data:`~evva_partner.contract.LEASE_FENCED_OPERATIONS` only: the token goes in the body
    (retract and unpin: in the query; the bulk send: in each item). A token the caller set is left as it is.
    ``token_for(creator_id, conversation_id)`` answers ``None`` when no lease is held there and raises
    :class:`~evva_partner.errors.LeaseLostError` when the held one was lost — so a fenced write is never sent
    without its token.
    """
    if op.operation_id not in contract.LEASE_FENCED_OPERATIONS:
        return op
    body = op.json if isinstance(op.json, Mapping) else None
    if op.operation_id == "bulkSendMessages":
        items = body.get(contract.F_ITEMS) if body is not None else None
        if body is None or not isinstance(items, list):
            return op
        fenced = [_fenced_item(item, token_for) for item in items]
        return replace(op, json={**body, contract.F_ITEMS: fenced})
    creator_id = op.ids.get("creator_id")
    if op.operation_id == "sendAiFanReply":
        conversation_id = body.get(contract.F_CONVERSATION_REF) if body is not None else None
    else:
        conversation_id = op.ids.get("conversation_id")
    if not isinstance(creator_id, str) or not isinstance(conversation_id, str):
        return op
    if op.operation_id in contract.LEASE_FENCED_BY_QUERY:
        if op.params and contract.Q_FENCING_TOKEN in op.params:
            return op
        token = token_for(creator_id, conversation_id)
        if token is None:
            return op
        return replace(op, params={**(op.params or {}), contract.Q_FENCING_TOKEN: _fencing(token)})
    if body is not None and body.get(contract.F_FENCING_TOKEN) is not None:
        return op
    token = token_for(creator_id, conversation_id)
    if token is None:
        return op
    return replace(op, json={**(body or {}), contract.F_FENCING_TOKEN: _fencing(token)})


def fenced_tokens(op: Op) -> list[tuple[int | None, str, str, str]]:
    """Every fencing token ``op`` carries (after :func:`with_lease_tokens`): ``(bulk item index or None,
    creator id, conversation id, token)`` — what a ``409 STALE_FENCING_TOKEN`` / ``LEASE_HELD`` refusal is
    about."""
    if op.operation_id not in contract.LEASE_FENCED_OPERATIONS:
        return []
    body = op.json if isinstance(op.json, Mapping) else None
    if op.operation_id == "bulkSendMessages":
        items = body.get(contract.F_ITEMS) if body is not None else None
        out: list[tuple[int | None, str, str, str]] = []
        for index, item in enumerate(items if isinstance(items, list) else []):
            if not isinstance(item, Mapping):
                continue
            creator, conversation = item.get("creatorId"), item.get("conversationId")
            item_token = item.get(contract.F_FENCING_TOKEN)
            if isinstance(creator, str) and isinstance(conversation, str) and item_token is not None:
                out.append((index, creator, conversation, str(item_token)))
        return out
    creator_id = op.ids.get("creator_id")
    if op.operation_id == "sendAiFanReply":
        conversation_id = body.get(contract.F_CONVERSATION_REF) if body is not None else None
    else:
        conversation_id = op.ids.get("conversation_id")
    if op.operation_id in contract.LEASE_FENCED_BY_QUERY:
        token: Any = (op.params or {}).get(contract.Q_FENCING_TOKEN)
    else:
        token = body.get(contract.F_FENCING_TOKEN) if body is not None else None
    if isinstance(creator_id, str) and isinstance(conversation_id, str) and token is not None:
        return [(None, creator_id, conversation_id, str(token))]
    return []


def _fenced_item(item: Any, token_for: TokenFor) -> Any:
    if not isinstance(item, Mapping) or item.get(contract.F_FENCING_TOKEN) is not None:
        return item
    creator_id, conversation_id = item.get("creatorId"), item.get("conversationId")
    if not isinstance(creator_id, str) or not isinstance(conversation_id, str):
        return item
    token = token_for(creator_id, conversation_id)
    return item if token is None else {**item, contract.F_FENCING_TOKEN: _fencing(token)}


def operation_request(
    operation_id: str, ids: Mapping[str, str | int], query: Mapping[str, object] | None, body: object
) -> Op:
    """The request of ANY operation of the table — what every generated ``client.operations`` method sends.

    Path ids are percent-encoded (non-empty); query values ``None`` are left out, booleans travel as
    ``true``/``false``; an operation whose spec has no request body sends none, an omitted optional body none.
    """
    params: Params | None = None
    if query:
        params = {key: query_value(value) for key, value in query.items() if value is not None} or None
    return _op(operation_id, params=params, json=body, **dict(ids))


def instant(value: datetime | str) -> str:
    """ISO 8601 UTC with milliseconds and ``Z`` (the platform's canonical instant)."""
    if isinstance(value, str):
        return value
    if value.tzinfo is None:
        raise ValueError("datetime must be timezone-aware")
    utc = value.astimezone(UTC)
    return utc.strftime("%Y-%m-%dT%H:%M:%S.") + f"{utc.microsecond // 1000:03d}Z"


def _params(**values: Any) -> Params | None:
    out: Params = {}
    for key, value in values.items():
        if value is None:
            continue
        out[key] = str(value)
    return out or None


def _limit(limit: int | None) -> int | None:
    if limit is not None and (not isinstance(limit, int) or isinstance(limit, bool) or limit < 1):
        raise ValueError("limit must be a positive integer")
    return limit


def _take(take: int | None) -> int | None:
    if take is not None and (not isinstance(take, int) or isinstance(take, bool) or take < 1):
        raise ValueError("take must be a positive integer")
    return take


def _skip(skip: int | None) -> int | None:
    if skip is not None and (not isinstance(skip, int) or isinstance(skip, bool) or skip < 0):
        raise ValueError("skip must be a non-negative integer")
    return skip


# ── app & accounts ─────────────────────────────────────────────────────────────────────────────────


def app_me() -> Op:
    return _op("getApplicationMe")


def app_capabilities() -> Op:
    return _op("getApplicationCapabilities")


def accounts_list() -> Op:
    return _op("listAccounts")


# ── conversations & messages ───────────────────────────────────────────────────────────────────────


def conversations_list(creator_id: str, *, cursor: str | None, take: int | None) -> Op:
    # listConversations pages by keyset `cursor` with `take` as the page size (only what the spec declares).
    return _op(
        "listConversations",
        creator_id=creator_id,
        params=_params(**{contract.Q_CURSOR: cursor, contract.Q_TAKE: _take(take)}),
    )


def conversation_context(creator_id: str, conversation_id: str) -> Op:
    return _op("getBuyerContext", creator_id=creator_id, conversation_id=conversation_id)


def messages_list(creator_id: str, conversation_id: str, *, before: str | None, limit: int | None) -> Op:
    # listMessages takes `before` and `take` only (reading forward is listMessagesAfter's `cursor`).
    return _op(
        "listMessages",
        creator_id=creator_id,
        conversation_id=conversation_id,
        params=_params(**{contract.Q_BEFORE: before, contract.Q_TAKE: _limit(limit)}),
    )


def _coordination(
    body: dict[str, Any], expected_last_message_id: str | None, fencing_token: str | int | None
) -> None:
    # Conversation coordination: conditional send (409 CONVERSATION_ADVANCED) and the lease's token
    # (409 STALE_FENCING_TOKEN), the token as the decimal string the lease answered.
    if expected_last_message_id is not None:
        body[contract.F_EXPECTED_LAST_MESSAGE_ID] = expected_last_message_id
    if fencing_token is not None:
        body[contract.F_FENCING_TOKEN] = _fencing(fencing_token)


def authorship_fields(authorship: str, operator_ref: str | None) -> dict[str, Any]:
    """``{authorship, operatorRef?}`` — an application's authorship declaration, checked as the server does.

    ``AI_AUTOMATED`` (scope ``write:messages:automated``) carries no operator; ``HUMAN_AUTHORED`` /
    ``AI_DRAFTED_HUMAN_SENT`` (scope ``write:messages:operator``) require the CRM operator's opaque
    ``operator_ref`` (1-64 printable ASCII, no surrounding whitespace). Refused here with ``ValueError`` so a
    malformed declaration never
    costs a request; the server re-checks it and the creator's consent (403 ``AUTHORSHIP_NOT_PERMITTED``).
    """
    if authorship not in contract.AUTHORSHIP_VALUES:
        raise ValueError(f"authorship must be one of {', '.join(contract.AUTHORSHIP_VALUES)}")
    fields: dict[str, Any] = {contract.F_AUTHORSHIP: authorship}
    if authorship in contract.OPERATOR_AUTHORSHIPS:
        if operator_ref is None or operator_ref == "":
            raise ValueError(f"authorship {authorship} needs operator_ref (the CRM operator's opaque id)")
        if len(operator_ref) > contract.OPERATOR_REF_MAX or not contract.OPERATOR_REF_PATTERN.match(
            operator_ref
        ):
            raise ValueError(
                "operator_ref must be 1-64 printable ASCII characters without surrounding spaces"
            )
        fields[contract.F_OPERATOR_REF] = operator_ref
    elif operator_ref is not None:
        raise ValueError("operator_ref goes with HUMAN_AUTHORED or AI_DRAFTED_HUMAN_SENT only")
    return fields


def send_message(
    creator_id: str,
    conversation_id: str,
    *,
    text: str | None,
    media_asset_ids: Sequence[str] = (),
    authorship: str = contract.DEFAULT_AUTHORSHIP,
    operator_ref: str | None = None,
    expected_last_message_id: str | None = None,
    fencing_token: str | int | None = None,
    reply_to_message_ref: str | None = None,
    view_once: bool | None = None,
    expires_at: datetime | str | None = None,
) -> Op:
    if (text is None or not text.strip()) and not media_asset_ids:
        raise ValueError("a message needs text, media, or both")
    # openapi SendMessageRequest: `attachments` is an array of Vault asset-id STRINGS (OpenAPI 1.2.0+).
    body: dict[str, Any] = authorship_fields(authorship, operator_ref)
    if text is not None:
        body[contract.F_BODY] = text
    if media_asset_ids:
        body[contract.F_ATTACHMENTS] = [_nonempty("media_asset_id", m) for m in media_asset_ids]
    if reply_to_message_ref is not None:
        body[contract.F_REPLY_TO_MESSAGE_REF] = _nonempty("reply_to_message_ref", reply_to_message_ref)
    # View-once and an expiry are behind action approval (a 202 APPROVAL_REQUIRED, re-sent with approval_id).
    if view_once is not None:
        body[contract.F_VIEW_ONCE] = view_once
    if expires_at is not None:
        body[contract.F_EXPIRES_AT] = instant(expires_at)
    _coordination(body, expected_last_message_id, fencing_token)
    return _op("sendMessage", creator_id=creator_id, conversation_id=conversation_id, json=body)


def edit_message(
    creator_id: str,
    conversation_id: str,
    message_id: str,
    *,
    body: str | None,
    expected_revision: int,
    fencing_token: str | int | None = None,
) -> Op:
    """``editMessage``: the new text (``None`` clears it) at ``expected_revision``; under a lease, the
    token."""
    if isinstance(expected_revision, bool) or not isinstance(expected_revision, int) or expected_revision < 0:
        raise ValueError("expected_revision must be the message's current revision (an integer >= 0)")
    payload: dict[str, Any] = {contract.F_BODY: body, contract.F_EXPECTED_REVISION: expected_revision}
    if fencing_token is not None:
        # Under a live lease every edit carries the lease's current token; the server refuses an
        # application's edit while staff (or another holder) holds the conversation.
        payload[contract.F_FENCING_TOKEN] = _fencing(fencing_token)
    return _op(
        "editMessage",
        creator_id=creator_id,
        conversation_id=conversation_id,
        message_id=message_id,
        json=payload,
    )


def retract_message(
    creator_id: str, conversation_id: str, message_id: str, *, fencing_token: str | int | None = None
) -> Op:
    """``retractMessage``: withdraw one of the application's own messages; under a lease, its token
    (query)."""
    params = None if fencing_token is None else {contract.Q_FENCING_TOKEN: _fencing(fencing_token)}
    return _op(
        "retractMessage",
        creator_id=creator_id,
        conversation_id=conversation_id,
        message_id=message_id,
        params=params,
    )


def _price_minor(value: int | str) -> str:
    text = str(value).strip() if not isinstance(value, bool) else ""
    if not text.isdigit() or text.startswith("0"):
        raise ValueError("price_minor must be a positive whole number of minor units (cents)")
    return text


def _paid_message_body(
    *,
    price_minor: int | str,
    currency: str,
    text: str | None,
    media: Sequence[str | Mapping[str, Any]],
    blur_preview: bool | None,
    view_once: bool | None,
    expires_at: datetime | str | None,
) -> dict[str, Any]:
    """The priced part of openapi ``SendPaidMessageRequest`` (additionalProperties false) — what the quotes
    take too. The send adds the authorship declaration and the coordination fields
    (:func:`send_paid_message`).
    """
    if currency != contract.CHAT_MONEY_CURRENCY:
        raise ValueError(f"currency must be {contract.CHAT_MONEY_CURRENCY}")
    if not media:
        raise ValueError("a paid message needs at least one media attachment")
    attachments: list[dict[str, Any]] = []
    for item in media:
        if isinstance(item, str):
            attachments.append({contract.F_MEDIA_ASSET_ID: _nonempty("media_asset_id", item)})
        else:
            attachments.append(dict(item))
    body: dict[str, Any] = {
        contract.F_PRICE: {
            contract.F_PRICE_MINOR: _price_minor(price_minor),
            contract.F_PRICE_CURRENCY: currency,
        },
        contract.F_ATTACHMENTS: attachments,
    }
    if text is not None:
        body[contract.F_BODY] = text
    if blur_preview is not None:
        body[contract.F_BLUR_PREVIEW] = blur_preview
    if view_once is not None:
        body[contract.F_VIEW_ONCE] = view_once
    if expires_at is not None:
        body[contract.F_EXPIRES_AT] = instant(expires_at)
    return body


def send_paid_message(
    creator_id: str,
    conversation_id: str,
    *,
    authorship: str = contract.DEFAULT_AUTHORSHIP,
    operator_ref: str | None = None,
    expected_last_message_id: str | None = None,
    fencing_token: str | int | None = None,
    **fields: Any,
) -> Op:
    """PPV (conditional for applications: over the agency's limit it answers 202). Declares authorship and
    carries the coordination fields exactly as a plain send."""
    body = _paid_message_body(**fields)
    body.update(authorship_fields(authorship, operator_ref))
    _coordination(body, expected_last_message_id, fencing_token)
    return _op("sendPaidMessage", creator_id=creator_id, conversation_id=conversation_id, json=body)


def quote_paid_message(creator_id: str, conversation_id: str, **fields: Any) -> Op:
    """What a price means for the buyer, the platform and the creator: the send body."""
    body = _paid_message_body(**fields)
    return _op("quotePaidMessage", creator_id=creator_id, conversation_id=conversation_id, json=body)


def quote_creator_paid_price(creator_id: str, **fields: Any) -> Op:
    """The creator-level quote: the send body without a conversation."""
    return _op("quoteCreatorPaidPrice", creator_id=creator_id, json=_paid_message_body(**fields))


def conversation_mark_read(creator_id: str, conversation_id: str) -> Op:
    # Open to applications: moves the unread watermark; no buyer-visible receipt for an application.
    return _op("markConversationRead", creator_id=creator_id, conversation_id=conversation_id, json={})


def message_status(creator_id: str, conversation_id: str, message_id: str) -> Op:
    return _op(
        "getMessageStatus", creator_id=creator_id, conversation_id=conversation_id, message_id=message_id
    )


# ── subscribers & fan lists ────────────────────────────────────────────────────────────────────────


def subscribers_list(creator_id: str, *, skip: int | None, take: int | None) -> Op:
    # listSubscribers is offset-paged: `skip` + `take`, no cursor.
    return _op(
        "listSubscribers",
        creator_id=creator_id,
        params=_params(**{contract.Q_SKIP: _skip(skip), contract.Q_TAKE: _take(take)}),
    )


def fan_lists_list(creator_id: str) -> Op:
    return _op("listFanLists", creator_id=creator_id)


# getFanList pages with `cursor` + `take`; the helper's `limit` argument is sent as `take`.
def fan_list_get(creator_id: str, list_key: str, *, cursor: str | None, limit: int | None) -> Op:
    return _op(
        "getFanList",
        creator_id=creator_id,
        list_key=list_key,
        params=_params(**{contract.Q_CURSOR: cursor, contract.Q_TAKE: _limit(limit)}),
    )


# ── buyer interest ─────────────────────────────────────────────────────────────────────────────────


def _since(since: datetime | date | str | None) -> str | None:
    """listBuyerInterest / getBuyerInterest ``since``: an instant (a timezone-aware ``datetime``, sent as the
    canonical instant), a calendar day (a ``date``, sent ``YYYY-MM-DD``: counted from the start of its UTC
    day) or the string as given. At most 30 days back — the server checks the window (400
    ``INVALID_REQUEST``)."""
    if since is None:
        return None
    if isinstance(since, datetime):
        return instant(since)
    if isinstance(since, date):
        return since.isoformat()
    return _nonempty("since", since)


def _signal(signal: str | None) -> str | None:
    # Not checked against contract.BUYER_INTEREST_SIGNALS: the vocabulary is open within v1, the server
    # refuses a word it does not know (400 INVALID_REQUEST).
    return None if signal is None else _nonempty("signal", signal)


def _interest_limit(limit: int | None) -> int | None:
    checked = _limit(limit)
    if checked is not None and checked > contract.BUYER_INTEREST_MAX_LIMIT:
        raise ValueError(f"limit must be between 1 and {contract.BUYER_INTEREST_MAX_LIMIT}")
    return checked


def buyer_interest_list(
    creator_id: str,
    *,
    since: datetime | date | str | None,
    signal: str | None,
    cursor: str | None,
    limit: int | None,
) -> Op:
    """``listBuyerInterest``: one summary per buyer, newest interest first; ``cursor`` continues the window
    and signal it was issued for."""
    return _op(
        "listBuyerInterest",
        creator_id=creator_id,
        params=_params(
            **{
                contract.Q_SINCE: _since(since),
                contract.Q_SIGNAL: _signal(signal),
                contract.Q_CURSOR: cursor,
                contract.Q_LIMIT: _interest_limit(limit),
            }
        ),
    )


def buyer_interest_get(creator_id: str, buyer_ref: str, *, since: datetime | date | str | None) -> Op:
    """``getBuyerInterest``: one buyer's summary plus a count per UTC day and signal."""
    return _op(
        "getBuyerInterest",
        creator_id=creator_id,
        buyer_ref=buyer_ref,
        params=_params(**{contract.Q_SINCE: _since(since)}),
    )


def buyer_conversation_open(creator_id: str, buyer_ref: str) -> Op:
    """``openBuyerConversation``: no body and no Idempotency-Key — attempted once (a repeat returns the same
    conversation and uses no daily limit)."""
    return _op("openBuyerConversation", creator_id=creator_id, buyer_ref=buyer_ref)


def sandbox_simulate_interest(
    creator_id: str, *, signal: str, content_id: str | None, conversation_id: str | None
) -> Op:
    """``simulateSandboxInterest`` — openapi ``SandboxSimulateRequest`` {signal, contentId?, conversationId?};
    ``content_id`` is required for ``content_liked`` / ``content_saved`` (refused here, before a request)."""
    body: dict[str, Any] = {contract.F_SIGNAL: _nonempty("signal", signal)}
    if content_id is not None:
        body[contract.F_CONTENT_ID] = _nonempty("content_id", content_id)
    elif signal in contract.BUYER_INTEREST_CONTENT_SIGNALS:
        raise ValueError(f"signal {signal} needs content_id (one of the creator's posts)")
    if conversation_id is not None:
        body[contract.F_CONVERSATION_ID] = _nonempty("conversation_id", conversation_id)
    return _op("simulateSandboxInterest", creator_id=creator_id, json=body)


# ── media ──────────────────────────────────────────────────────────────────────────────────────────


def media_assets_list(
    creator_id: str, *, skip: int | None, take: int | None, library: str | None, kind: str | None = None
) -> Op:
    # listMediaAssets is offset-paged: `skip` + `take`, no cursor.
    return _op(
        "listMediaAssets",
        creator_id=creator_id,
        params=_params(
            **{
                contract.Q_SKIP: _skip(skip),
                contract.Q_TAKE: _take(take),
                contract.Q_LIBRARY: library,
                contract.Q_KIND: kind,
            }
        ),
    )


def media_upload_create(
    creator_id: str,
    *,
    kind: str,
    mime_type: str,
    size_bytes: int,
    sha256: str,
    library: str | None,
    supports_resumable: bool = False,
) -> Op:
    body: dict[str, Any] = {
        contract.F_UPLOAD_KIND: kind,
        contract.F_UPLOAD_MIME_TYPE: mime_type,
        contract.F_UPLOAD_SIZE_BYTES: size_bytes,
        contract.F_UPLOAD_SHA256: sha256,
    }
    if library is not None:
        body[contract.F_UPLOAD_LIBRARY] = library
    if supports_resumable:
        # Resumable upload: at or above the deployment's threshold the answer is the MULTIPART descriptor.
        body[contract.F_UPLOAD_SUPPORTS_RESUMABLE] = True
    return _op("createUploadSession", creator_id=creator_id, json=body)


def media_upload_finalize(creator_id: str, upload_session_id: str) -> Op:
    # Today's finalize route reads no body; `{}` keeps the request JSON. It is idempotent by itself
    # (REPLAYED -> 200), and the SDK still sends a key derived from the create call's key.
    return _op("finalizeUploadSession", creator_id=creator_id, upload_session_id=upload_session_id, json={})


def media_fetch_grant(creator_id: str, media_asset_id: str, *, role: str) -> Op:
    # openapi CreateMediaFetchGrantRequest {role} (additionalProperties false): a delivery role, never
    # `original`; an empty body is refused.
    body = {contract.F_ROLE: _nonempty("role", role)}
    return _op("createMediaFetchGrant", creator_id=creator_id, media_asset_id=media_asset_id, json=body)


# ── content and profile ────────────────────────────────────────────────────────────────────────────


def content_list(creator_id: str, *, skip: int | None, take: int | None, status: str | None) -> Op:
    return _op(
        "listContent",
        creator_id=creator_id,
        params=_params(**{contract.Q_SKIP: skip, contract.Q_TAKE: take, contract.Q_STATUS: status}),
    )


def content_create(creator_id: str, body: Mapping[str, Any]) -> Op:
    return _op("createContent", creator_id=creator_id, json=dict(body))


def content_update(creator_id: str, content_id: str, body: Mapping[str, Any]) -> Op:
    return _op("updateContent", creator_id=creator_id, content_id=content_id, json=dict(body))


def content_attach_media(creator_id: str, content_id: str, media_asset_id: str) -> Op:
    return _op(
        "attachContentMedia",
        creator_id=creator_id,
        content_id=content_id,
        media_asset_id=media_asset_id,
        json={},
    )


def profile_get(creator_id: str) -> Op:
    return _op("getAccountProfile", creator_id=creator_id)


def profile_update(creator_id: str, body: Mapping[str, Any]) -> Op:
    return _op("updateAccountProfile", creator_id=creator_id, json=dict(body))


# ── mass messages, automations ─────────────────────────────────────────────────────────────────────


def mass_messages_list(creator_id: str, *, skip: int | None, take: int | None) -> Op:
    # SERVED offset paging (see contract.MASS_MESSAGES_PATH); take is 1..200 on the server.
    if skip is not None and (isinstance(skip, bool) or skip < 0):
        raise ValueError("skip must be >= 0")
    return _op(
        "listMassMessages",
        creator_id=creator_id,
        params=_params(**{contract.Q_SKIP: skip, contract.Q_TAKE: _limit(take)}),
    )


def mass_message_create(
    creator_id: str,
    *,
    text: str,
    media_asset_ids: Sequence[str] = (),
    segment_criteria: Mapping[str, Any] | None = None,
    scheduled_at: datetime | str | None = None,
    authorship: str = contract.DEFAULT_AUTHORSHIP,
    operator_ref: str | None = None,
) -> Op:
    # The server also accepts `mediaAssetIds` for `attachments`; the SDK sends `attachments` only. An
    # application's campaign must declare its authorship.
    body: dict[str, Any] = {contract.F_BODY: text, **authorship_fields(authorship, operator_ref)}
    if media_asset_ids:
        body[contract.F_ATTACHMENTS] = [_nonempty("media_asset_id", m) for m in media_asset_ids]
    if segment_criteria is not None:
        body[contract.F_SEGMENT_CRITERIA] = dict(segment_criteria)
    if scheduled_at is not None:
        body[contract.F_SCHEDULED_AT] = instant(scheduled_at)
    return _op("createMassMessage", creator_id=creator_id, json=body)


def mass_message_queue(
    creator_id: str,
    mass_message_id: str,
    *,
    authorship: str = contract.DEFAULT_AUTHORSHIP,
    operator_ref: str | None = None,
) -> Op:
    # Queueing declares who presses send.
    body = authorship_fields(authorship, operator_ref)
    return _op("queueMassMessage", creator_id=creator_id, mid=mass_message_id, json=body)


def mass_message_cancel(creator_id: str, mass_message_id: str) -> Op:
    return _op("cancelMassMessage", creator_id=creator_id, mid=mass_message_id, json={})


def automations_list(creator_id: str) -> Op:
    return _op("listMessageAutomations", creator_id=creator_id)


def automation_get(creator_id: str, trigger: str) -> Op:
    # The TypeScript, Go and PHP SDKs offer the same call.
    return _op("getMessageAutomation", creator_id=creator_id, trigger=trigger)


def _declared(rule: Mapping[str, Any], authorship: str | None, operator_ref: str | None) -> dict[str, Any]:
    """``rule`` with its authorship declaration: the arguments', else the rule's own, else
    ``AI_AUTOMATED``."""
    body = dict(rule)
    declared = authorship if authorship is not None else body.get(contract.F_AUTHORSHIP)
    ref = operator_ref if operator_ref is not None else body.get(contract.F_OPERATOR_REF)
    body.pop(contract.F_OPERATOR_REF, None)
    body.update(authorship_fields(str(declared or contract.DEFAULT_AUTHORSHIP), ref))
    return body


def automation_put(
    creator_id: str,
    trigger: str,
    rule: Mapping[str, Any],
    *,
    authorship: str | None = None,
    operator_ref: str | None = None,
) -> Op:
    body = _declared(rule, authorship, operator_ref)
    return _op("upsertMessageAutomation", creator_id=creator_id, trigger=trigger, json=body)


def automation_delete(creator_id: str, trigger: str) -> Op:
    return _op("deleteMessageAutomation", creator_id=creator_id, trigger=trigger)


def automation_history(creator_id: str, trigger: str) -> Op:
    # openapi listMessageAutomationHistory: ONE document {rule, sends} (the last 50), no paging parameters.
    return _op("listMessageAutomationHistory", creator_id=creator_id, trigger=trigger)


def ice_breaker_get(creator_id: str) -> Op:
    return _op("getIceBreaker", creator_id=creator_id)


def ice_breaker_put(
    creator_id: str,
    rule: Mapping[str, Any],
    *,
    authorship: str | None = None,
    operator_ref: str | None = None,
) -> Op:
    return _op("upsertIceBreaker", creator_id=creator_id, json=_declared(rule, authorship, operator_ref))


# ── coordination: lease & handoff (see contract) ──────────────────────────────────────────────────────


def lease_get(creator_id: str, conversation_id: str) -> Op:
    return _op("getConversationLease", creator_id=creator_id, conversation_id=conversation_id)


def lease(
    creator_id: str,
    conversation_id: str,
    *,
    action: str,
    ttl_seconds: int | None = None,
    fencing_token: str | int | None = None,
) -> Op:
    if action not in (
        contract.LEASE_ACTION_ACQUIRE,
        contract.LEASE_ACTION_RENEW,
        contract.LEASE_ACTION_RELEASE,
    ):
        raise ValueError("action must be acquire, renew or release")
    if action != contract.LEASE_ACTION_ACQUIRE and fencing_token is None:
        raise ValueError(f"{action} requires the fencing_token returned by acquire")
    body: dict[str, Any] = {contract.F_LEASE_ACTION: action}
    if ttl_seconds is not None:
        body[contract.F_TTL_SECONDS] = ttl_seconds
    if fencing_token is not None:
        body[contract.F_FENCING_TOKEN] = _fencing(fencing_token)
    return _op("manageConversationLease", creator_id=creator_id, conversation_id=conversation_id, json=body)


def handoff(
    creator_id: str, conversation_id: str, *, reason: str | None, fencing_token: str | int | None
) -> Op:
    # HandoffRequest {to?, applicationId?, fencingToken?, reason?, takeover?}: an application hands to a
    # person (`to` HUMAN, the server's default for it); `reason` is a machine code; `note` (free text) is
    # refused.
    body: dict[str, Any] = {}
    if reason is not None:
        body[contract.F_REASON] = reason
    if fencing_token is not None:
        body[contract.F_FENCING_TOKEN] = _fencing(fencing_token)
    return _op("handoffConversation", creator_id=creator_id, conversation_id=conversation_id, json=body)


# ── events & bulk ──────────────────────────────────────────────────────────────────────────────────


def events_list(*, after: str | None, limit: int | None) -> Op:
    return _op("listEvents", params=_params(**{contract.Q_AFTER: after, contract.Q_LIMIT: _limit(limit)}))


def _fencing(value: str | int) -> str:
    text = str(value) if not isinstance(value, bool) else ""
    if not text.isdigit() or text.startswith("0"):
        raise ValueError("fencing_token must be the positive integer the lease returned")
    return text


def events_checkpoint_get(
    *, consumer: str, partitions: Sequence[int] | None, fencing_token: str | int | None
) -> Op:
    """Acquire, take over or renew a consumer group's partition lease (see contract)."""
    params: dict[str, Any] = {contract.Q_CONSUMER: _nonempty("consumer", consumer)}
    if partitions is not None:
        params[contract.Q_PARTITIONS] = ",".join(str(int(p)) for p in partitions)
    if fencing_token is not None:
        params[contract.Q_FENCING_TOKEN] = _fencing(fencing_token)
    return _op("getEventCheckpoint", params=_params(**params))


def events_checkpoint(*, consumer: str, cursor: str, fencing_token: str | int) -> Op:
    # {consumer, cursor, fencingToken} — the token is REQUIRED and travels as a decimal string.
    body: dict[str, Any] = {
        contract.F_CONSUMER: _nonempty("consumer", consumer),
        contract.EV_CURSOR: _nonempty("cursor", cursor),
        contract.F_FENCING_TOKEN: _fencing(fencing_token),
    }
    return _op("commitEventCheckpoint", json=body)


def bulk_item_idempotency_key(batch_key: str, index: int) -> str:
    """The key the server sends bulk item ``index`` under: base64url(SHA-256("evva.bulk.messages.v1:" +
    batch key + ":" + index)), unpadded. One item can be retried alone through a send with this key."""
    digest = hashlib.sha256(f"evva.bulk.messages.v1:{batch_key}:{index}".encode()).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


_BULK_ITEM_FIELDS = (
    "creatorId",
    "conversationId",
    contract.F_BODY,
    contract.F_ATTACHMENTS,
    contract.F_AUTHORSHIP,
    # The authorship declaration applies on the bulk path too: a live operator's item names them.
    contract.F_OPERATOR_REF,
    # Each item is validated as a single send: under a live lease it carries that lease's current token.
    contract.F_FENCING_TOKEN,
    contract.F_VIEW_ONCE,
    contract.F_EXPIRES_AT,
)


def bulk_messages(items: Iterable[Mapping[str, Any]]) -> Op:
    # OpenAPI 1.4.0: {items: [{creatorId, conversationId, body, attachments?, authorship?}]}
    # under ONE batch Idempotency-Key; per-item keys are derived server-side (bulk_item_idempotency_key), so
    # the SDK sends only the schema's fields (plus the authorship declaration's operatorRef).
    batch = []
    for item in items:
        for required in ("creatorId", "conversationId", contract.F_BODY):
            if not item.get(required):
                raise ValueError(f"every bulk item needs {required}")
        clean = {key: item[key] for key in _BULK_ITEM_FIELDS if item.get(key) is not None}
        clean.update(
            authorship_fields(
                str(clean.get(contract.F_AUTHORSHIP, contract.DEFAULT_AUTHORSHIP)),
                clean.get(contract.F_OPERATOR_REF),
            )
        )
        if contract.F_FENCING_TOKEN in clean:
            clean[contract.F_FENCING_TOKEN] = _fencing(clean[contract.F_FENCING_TOKEN])
        batch.append(clean)
    if not batch:
        raise ValueError("a bulk request needs at least one item")
    if len(batch) > contract.BULK_MAX_ITEMS:
        raise ValueError(f"a bulk request carries at most {contract.BULK_MAX_ITEMS} items")
    return _op("bulkSendMessages", json={contract.F_ITEMS: batch})
