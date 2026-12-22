"""EVERY generated operation is callable and sends exactly what openapi.yaml describes (100% coverage).

Table-driven over ``contract.OPERATION_SPECS_BY_ID``: each ``client.operations.<snake_case(operationId)>``
(sync and async) is called against the local mock server with a distinct id per path parameter, a value for
every query parameter and a probe body, and the wire is asserted — method, path (ids percent-encoded), query,
JSON body, ``Idempotency-Key`` exactly where the spec declares it (the parity rule), ``Partner-Approval-Id``
when given, bytes for the binary operation — so an operation the table lists but the SDK cannot send fails
here by name.
"""

from __future__ import annotations

import inspect
import typing
from typing import Any

import pytest

from evva_partner import (
    ApprovalRequiredError,
    AsyncEvvaPartnerClient,
    EvvaPartnerClient,
    RateLimitedError,
    schemas,
)
from evva_partner import _ops as c_ops
from evva_partner import contract as c
from evva_partner._generated.operations import AsyncOperations, Operations
from evva_partner._opspec import OperationSpec, snake
from mock_http import MockServer, Recorded, Resp

#: Sent by auth.py (form bodies, client authentication), not through ``client.operations``.
AUTH = {"issueToken", "revokeToken"}
OFFERED = sorted(op for op in c.OPERATION_SPECS_BY_ID if op not in AUTH)


def sample_id(name: str) -> str:
    # A character that must be percent-encoded, so the test proves the encoding.
    return f"id {name}"


def wire_path(spec: OperationSpec) -> str:
    """The concrete path the mock server sees for :func:`sample_id` values."""
    path = spec.path
    for param in spec.params:
        if param.location == "path":
            path = path.replace("{" + param.name + "}", sample_id(param.py_name).replace(" ", "%20"))
    return path


def arguments(spec: OperationSpec) -> tuple[list[Any], dict[str, Any], dict[str, str], Any]:
    """Positional args, keyword args, the expected query and the expected JSON body of one call."""
    args: list[Any] = [sample_id(p.py_name) for p in spec.params if p.location == "path"]
    kwargs: dict[str, Any] = {}
    query: dict[str, str] = {}
    for param in spec.params:
        if param.location == "query":
            kwargs[param.py_name] = f"q-{param.name}"
            query[param.name] = f"q-{param.name}"
    body: Any = None
    if spec.body == "json":
        body = {"probe": spec.operation_id}
        if spec.body_required:
            args.append(body)
        else:
            kwargs["body"] = body
    # An operation without a request body sends none; an omitted optional body none either.
    return args, kwargs, query, body


def respond_for(spec: OperationSpec) -> Resp:
    if spec.binary:
        return Resp(
            200, body=b"\x00bytes-of-" + spec.operation_id.encode(), headers={"Content-Type": "image/png"}
        )
    if spec.success == (204,):
        return Resp(204)
    return Resp(200, {"ok": spec.operation_id})


def check_wire(spec: OperationSpec, recorded: Recorded, query: dict[str, str], body: Any) -> None:
    assert recorded.method == spec.method, spec.operation_id
    assert recorded.query == query, spec.operation_id
    sent = recorded.json if recorded.body else None
    assert sent == body, spec.operation_id
    key = recorded.header("idempotency-key")
    if spec.idempotency is not None:
        assert key is not None, spec.operation_id
        assert c.IDEMPOTENCY_KEY_PATTERN.match(key), spec.operation_id
    else:
        assert key is None, spec.operation_id
    assert recorded.header("authorization") == "Bearer evpa_test_tok1"
    assert recorded.header("x-request-id")


def test_the_table_has_every_operation_once_and_a_method_for_each() -> None:
    assert len(c.OPERATIONS) == len(c.OPERATION_SPECS_BY_ID) == len(set(c.OPERATIONS))
    for operation_id in OFFERED:
        name = snake(operation_id)
        assert callable(getattr(Operations, name)), operation_id
        assert inspect.iscoroutinefunction(getattr(AsyncOperations, name)), operation_id
    # Nothing else: every public method is an operation or the iterator of a cursor-paged one.
    public = {n for n in vars(Operations) if not n.startswith("_")}
    expected = {snake(o) for o in OFFERED}
    assert {n for n in public if not n.startswith("iter_")} == expected
    assert {n[len("iter_") :] for n in public if n.startswith("iter_")} <= expected


def test_every_operation_sends_what_the_spec_describes(server: MockServer, client: EvvaPartnerClient) -> None:
    for operation_id in OFFERED:
        spec = c.OPERATION_SPECS_BY_ID[operation_id]
        server.on(spec.method, wire_path(spec), respond_for(spec))
    called = 0
    for operation_id in OFFERED:
        spec = c.OPERATION_SPECS_BY_ID[operation_id]
        args, kwargs, query, body = arguments(spec)
        before = len(server.requests)
        result = getattr(client.operations, snake(operation_id))(*args, **kwargs)
        recorded = [r for r in server.requests[before:] if r.path != c.TOKEN_PATH]
        assert len(recorded) == 1, operation_id
        assert recorded[0].path == wire_path(spec), operation_id
        check_wire(spec, recorded[0], query, body)
        if spec.binary:
            assert result == b"\x00bytes-of-" + operation_id.encode()
        elif spec.success == (204,):
            assert result is None, operation_id
        else:
            assert result == {"ok": operation_id}, operation_id
        called += 1
    assert called == len(OFFERED) == len(c.OPERATIONS) - len(AUTH)


async def test_every_async_operation_sends_what_the_spec_describes(
    server: MockServer, aclient: AsyncEvvaPartnerClient
) -> None:
    for operation_id in OFFERED:
        spec = c.OPERATION_SPECS_BY_ID[operation_id]
        server.on(spec.method, wire_path(spec), respond_for(spec))
    for operation_id in OFFERED:
        spec = c.OPERATION_SPECS_BY_ID[operation_id]
        args, kwargs, query, body = arguments(spec)
        before = len(server.requests)
        result = await getattr(aclient.operations, snake(operation_id))(*args, **kwargs)
        recorded = [r for r in server.requests[before:] if r.path != c.TOKEN_PATH]
        assert len(recorded) == 1, operation_id
        assert recorded[0].path == wire_path(spec), operation_id
        check_wire(spec, recorded[0], query, body)
        if spec.binary:
            assert isinstance(result, bytes)
        elif spec.success != (204,):
            assert result == {"ok": operation_id}


def test_conditional_operations_take_an_approval_and_raise_approval_required(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    """A conditional operation answers 202 APPROVAL_REQUIRED and did NOTHING; the same
    call re-sent with ``approval_id=`` carries ``Partner-Approval-Id``."""
    conditional = [s for s in c.OPERATION_SPECS_BY_ID.values() if s.conditional]
    assert len(conditional) >= 40
    for spec in conditional:
        assert "approval_id" in inspect.signature(getattr(Operations, snake(spec.operation_id))).parameters
    spec = c.OPERATION_SPECS_BY_ID["acceptMarketplaceMatch"]  # conditional, Idempotency-Key required
    pending = {
        "code": "APPROVAL_REQUIRED",
        "error": "A person must approve this action",
        "approvalId": "apr_" + "a" * 24,
        "status": "PENDING",
        "reason": "NO_POLICY",
        "expiresAt": "2026-12-03T10:00:00.000Z",
        "requestId": "rq-1",
    }
    server.on(spec.method, wire_path(spec), Resp(202, pending), Resp(200, {"match": {"ref": "m"}}))
    args, _, _, _ = arguments(spec)
    with pytest.raises(ApprovalRequiredError) as info:
        client.operations.accept_marketplace_match(*args, idempotency_key="accept-match-1")
    error = info.value
    assert (error.approval_id, error.approval_status, error.reason) == (
        "apr_" + "a" * 24,
        "PENDING",
        "NO_POLICY",
    )
    assert error.expires_at == "2026-12-03T10:00:00.000Z"
    assert error.idempotency_key == "accept-match-1"  # the key the refused call went out under
    assert len(server.calls(spec.method, wire_path(spec))) == 1  # a 202 is never retried
    client.operations.accept_marketplace_match(
        *args, idempotency_key="accept-match-1", approval_id=error.approval_id
    )
    first, resent = server.calls(spec.method, wire_path(spec))
    assert resent.header("partner-approval-id") == "apr_" + "a" * 24
    assert resent.header("idempotency-key") == first.header("idempotency-key") == "accept-match-1"
    assert resent.json == first.json  # the SAME payload — the approval binds it


def test_a_429_names_its_level(server: MockServer, client: EvvaPartnerClient) -> None:
    """429 TOO_MANY_MESSAGES + ``details.level``; ``Retry-After`` honoured before giving up."""
    body = {
        "code": "TOO_MANY_MESSAGES",
        "error": "slow down",
        "details": {"retryAfterSec": 2, "level": "agency"},
    }
    path = "/partner/v1/accounts/cr_1/conversations/cv_1/messages"
    server.on("POST", path, Resp(429, body, headers={"Retry-After": "2"}))
    with pytest.raises(RateLimitedError) as info:
        client.operations.send_message("cr_1", "cv_1", {"body": "hi", "authorship": "AI_AUTOMATED"})
    assert info.value.level == "agency"
    assert info.value.code == c.CODE_TOO_MANY_MESSAGES
    assert info.value.retry_after == 2.0
    assert len(server.calls("POST", path)) == 3  # keyed mutation: retried within the policy, then raised
    assert set(c.RATE_LIMIT_LEVELS) == {
        "conversation",
        "sender",
        "creator",
        "application",
        "agency",
        "platform",
    }
    # The same words openapi publishes (RateLimitError.details.level).
    assert typing.get_args(schemas.RateLimitErrorDetailsLevel) == c.RATE_LIMIT_LEVELS


def test_an_operation_without_a_declared_key_is_attempted_once(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    """Parity rule: Idempotency-Key only where openapi declares it; otherwise one attempt, no retry —
    the lease acquire and the handoff among them; markConversationRead sends no body, no key."""
    declared = [s for s in c.OPERATION_SPECS_BY_ID.values() if s.idempotency is not None]
    assert len(declared) >= 50
    for operation_id in OFFERED:
        parameters = inspect.signature(getattr(Operations, snake(operation_id))).parameters
        declares = c.OPERATION_SPECS_BY_ID[operation_id].idempotency is not None
        assert ("idempotency_key" in parameters) == declares, operation_id
    spec = c.OPERATION_SPECS_BY_ID["manageConversationLease"]
    assert spec.idempotency is None
    assert c.OPERATION_SPECS_BY_ID["handoffConversation"].idempotency is None
    with pytest.raises(ValueError, match="declares no Idempotency-Key"):
        client._call(c_ops.lease("cr_1", "cv_1", action="acquire"), idempotency_key="k")
    path = wire_path(spec)
    server.on(
        "POST", path, Resp(503, {"code": "SERVICE_UNAVAILABLE", "error": "x"}, headers={"Retry-After": "0"})
    )
    args, _, _, _ = arguments(spec)
    with pytest.raises(Exception, match="503"):
        client.operations.manage_conversation_lease(args[0], args[1], {"action": "acquire"})
    assert len(server.calls("POST", path)) == 1
    assert server.calls("POST", path)[0].header("idempotency-key") is None
    read = "/partner/v1/accounts/cr_1/conversations/cv_1/read"
    server.on("POST", read, Resp(200, {"id": "cv_1", "lastMessageAt": None, "unreadCount": 0}))
    client.conversations.mark_read("cr_1", "cv_1")
    (marked,) = server.calls("POST", read)
    assert marked.body == b""
    assert marked.header("idempotency-key") is None


def test_cursor_paged_lists_have_iterators(server: MockServer, client: EvvaPartnerClient) -> None:
    pages = {
        None: {"items": [{"tagId": "t1"}, {"tagId": "t2"}], "nextCursor": "p2"},
        "p2": {"items": [{"tagId": "t3"}], "nextCursor": None},
    }

    def respond(req: Recorded) -> Resp:
        assert req.query.get("q") == "beach"
        return Resp(200, pages[req.query.get("cursor")])

    server.on("GET", "/partner/v1/accounts/cr_1/media/tags", respond)
    tags = client.operations.iter_list_media_tags("cr_1", q="beach")
    assert [t["tagId"] for t in tags] == ["t1", "t2", "t3"]


#: Every paged list of the public spec (plan.mjs's ``pagingOf``: cursor or offset paging) — pinned, so a list
#: that stops paging, or a new one, shows up here by name. 20 cursor-paged, 6 offset-paged.
PAGED = {
    "getFanList",
    "listBuyerInterest",
    "listContentComments",
    "listConversationLinks",
    "listConversationMedia",
    "listConversations",
    "listEvents",
    "listFans",
    "listMarketplaceDeals",
    "listMarketplaceInboxRequests",
    "listMarketplaceListings",
    "listMarketplaceNegotiations",
    "listMediaAlbumAssets",
    "listMediaAlbums",
    "listMediaAssetUsage",
    "listMediaTags",
    "listMessages",
    "listMessagesAfter",
    "searchConversationMessages",
    "searchProviderAssets",
    # offset (skip + take)
    "listContent",
    "listCreatorOrderConversations",
    "listCreatorOrders",
    "listMassMessages",
    "listMediaAssets",
    "listSubscribers",
}


def test_every_paged_list_has_a_generated_iterator_sync_and_async() -> None:
    for cls in (Operations, AsyncOperations):
        iterators = {n[len("iter_") :] for n in vars(cls) if n.startswith("iter_")}
        assert iterators == {snake(o) for o in PAGED}, cls.__name__


def test_every_operation_takes_per_call_headers_and_sends_them(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    """``headers=`` on EVERY operation (keyword-only, optional): ``X-Creator-Id`` and any other extra
    header go out with that call only."""
    for operation_id in OFFERED:
        parameter = inspect.signature(getattr(Operations, snake(operation_id))).parameters["headers"]
        assert parameter.kind == inspect.Parameter.KEYWORD_ONLY, operation_id
        assert parameter.default is None, operation_id
    server.on("GET", "/partner/v1/accounts/cr_1/fans", Resp(200, {"items": [], "nextCursor": None}))
    client.operations.list_fans("cr_1", headers={"X-Creator-Id": "cr_1", "X-Trace": "t-1"})
    client.operations.list_fans("cr_1")
    with_header, without = server.calls("GET", "/partner/v1/accounts/cr_1/fans")
    assert with_header.header("x-creator-id") == "cr_1"
    assert with_header.header("x-trace") == "t-1"
    assert without.header("x-creator-id") is None
    assert with_header.header("authorization") == "Bearer evpa_test_tok1"


@pytest.mark.parametrize(
    "name",
    [
        "Authorization",
        "idempotency-key",
        "Partner-Approval-Id",
        "X-Request-Id",
        "User-Agent",
        "Accept",
        "Content-Type",
        "Host",
    ],
)
def test_reserved_headers_cannot_be_overridden(
    server: MockServer, client: EvvaPartnerClient, name: str
) -> None:
    path = "/partner/v1/accounts/cr_1/conversations/cv_1/messages"
    server.on("POST", path, Resp(201, {"message": {"id": "m"}}))
    with pytest.raises(ValueError, match="headers= cannot set"):
        client.operations.send_message(
            "cr_1", "cv_1", {"body": "hi", "authorship": "AI_AUTOMATED"}, headers={name: "forged"}
        )
    with pytest.raises(ValueError, match="headers= cannot set"):
        client.request("GET", "/partner/v1/app/me", headers={name: "forged"})
    assert server.calls("POST", path) == []


async def test_async_operations_send_per_call_headers(
    server: MockServer, aclient: AsyncEvvaPartnerClient
) -> None:
    server.on("GET", "/partner/v1/accounts/cr_1/fans", Resp(200, {"items": [], "nextCursor": None}))
    await aclient.operations.list_fans("cr_1", headers={"X-Creator-Id": "cr_1"})
    (sent,) = server.calls("GET", "/partner/v1/accounts/cr_1/fans")
    assert sent.header("x-creator-id") == "cr_1"
    with pytest.raises(ValueError, match="headers= cannot set"):
        await aclient.operations.list_fans("cr_1", headers={"Idempotency-Key": "k"})


def test_an_integer_path_parameter_is_an_int(server: MockServer, client: EvvaPartnerClient) -> None:
    """``getAiWorkflowRevision``'s ``revision`` is ``integer`` in the spec — the only integer path parameter —
    so the method takes an ``int`` and sends it in decimal."""
    parameters = inspect.signature(Operations.get_ai_workflow_revision).parameters
    assert parameters["revision"].annotation == "int"  # the module's annotations are strings (PEP 563)
    assert parameters["creator_id"].annotation == "str"
    path = "/partner/v1/accounts/cr_1/ai/workflows/wf_1/revisions/3"
    server.on("GET", path, Resp(200, {"workflow": {"ref": "wf_1"}}))
    assert client.operations.get_ai_workflow_revision("cr_1", "wf_1", 3) == {"workflow": {"ref": "wf_1"}}
    assert len(server.calls("GET", path)) == 1
    with pytest.raises(ValueError, match="revision must be"):
        client.operations.get_ai_workflow_revision("cr_1", "wf_1", True)  # a bool is not a revision


def test_before_cursor_iterators_follow_next_cursor(server: MockServer, client: EvvaPartnerClient) -> None:
    path = "/partner/v1/accounts/cr_1/conversations/cv_1/links"
    pages = {
        None: {"items": [{"messageRef": "l1"}, {"messageRef": "l2"}], "nextCursor": "b2", "hasMore": True},
        "b2": {"items": [{"messageRef": "l3"}], "nextCursor": None, "hasMore": False},
    }
    server.on("GET", path, lambda req: Resp(200, pages[req.query.get("before")]))
    links = client.operations.iter_list_conversation_links("cr_1", "cv_1", take=2)
    assert [link["messageRef"] for link in links] == ["l1", "l2", "l3"]
    assert [r.query for r in server.calls("GET", path)] == [{"take": "2"}, {"before": "b2", "take": "2"}]


def test_after_cursor_iterators_stop_on_has_more_false(server: MockServer, client: EvvaPartnerClient) -> None:
    pages = {
        "c0": {"items": [{"eventId": "e1"}], "nextCursor": "c1", "hasMore": True},
        "c1": {"items": [{"eventId": "e2"}], "nextCursor": "c2", "hasMore": False},
    }
    server.on("GET", "/partner/v1/events", lambda req: Resp(200, pages[req.query["after"]]))
    events = client.operations.iter_list_events(after="c0", limit=1)
    assert [e["eventId"] for e in events] == ["e1", "e2"]
    assert len(server.calls("GET", "/partner/v1/events")) == 2


def test_offset_iterators_advance_skip_until_total(server: MockServer, client: EvvaPartnerClient) -> None:
    path = "/partner/v1/accounts/cr_1/subscribers"

    def respond(req: Recorded) -> Resp:
        skip = int(req.query.get("skip", "0"))
        rows = [{"buyerRef": f"s{n}"} for n in range(5)][skip : skip + 2]
        return Resp(200, {"items": rows, "total": 5, "skip": skip, "take": 2})

    server.on("GET", path, respond)
    ids = [s.get("buyerRef") for s in client.operations.iter_list_subscribers("cr_1", take=2)]
    assert ids == ["s0", "s1", "s2", "s3", "s4"]
    assert [r.query for r in server.calls("GET", path)] == [
        {"take": "2"},
        {"take": "2", "skip": "2"},
        {"take": "2", "skip": "4"},
    ]


def test_offset_iterators_stop_on_a_short_or_empty_page(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    """Without ``total``: a page shorter than ``take`` is the last; without ``take`` an empty page ends
    it."""
    orders = "/partner/v1/accounts/cr_1/orders"
    server.on(
        "GET",
        orders,
        Resp(200, {"orders": [{"id": "o1"}, {"id": "o2"}]}),
        Resp(200, {"orders": [{"id": "o3"}]}),
    )
    assert [o["id"] for o in client.operations.iter_list_creator_orders("cr_1", take=2, skip=10)] == [
        "o1",
        "o2",
        "o3",
    ]
    assert [r.query.get("skip") for r in server.calls("GET", orders)] == ["10", "12"]
    mass = "/partner/v1/accounts/cr_1/mass-messages"
    server.on("GET", mass, Resp(200, {"items": [{"id": "x1"}]}), Resp(200, {"items": []}))
    assert [m["id"] for m in client.operations.iter_list_mass_messages("cr_1")] == ["x1"]
    assert [r.query.get("skip") for r in server.calls("GET", mass)] == [None, "1"]


async def test_async_offset_and_cursor_iterators(server: MockServer, aclient: AsyncEvvaPartnerClient) -> None:
    content = "/partner/v1/accounts/cr_1/content"
    server.on(
        "GET",
        content,
        Resp(200, {"items": [{"id": "c1"}, {"id": "c2"}], "total": 3}),
        Resp(200, {"items": [{"id": "c3"}], "total": 3}),
    )
    assert [c["id"] async for c in aclient.operations.iter_list_content("cr_1", take=2)] == ["c1", "c2", "c3"]
    assert [r.query.get("skip") for r in server.calls("GET", content)] == [None, "2"]
    search = "/partner/v1/accounts/cr_1/conversations/cv_1/messages/search"
    pages = {
        None: {"items": [{"messageRef": "h1"}], "nextCursor": "k1", "hasMore": True},
        "k1": {"items": [{"messageRef": "h2"}], "nextCursor": None, "hasMore": False},
    }
    server.on("GET", search, lambda req: Resp(200, pages[req.query.get("before")]))
    hits = aclient.operations.iter_search_conversation_messages("cr_1", "cv_1", q="hello")
    assert [h["messageRef"] async for h in hits] == ["h1", "h2"]
    assert {r.query["q"] for r in server.calls("GET", search)} == {"hello"}
