"""What the generated modules share with the hand-written ones.

The contract generator writes ``_generated/spec.py`` (one :class:`OperationSpec` per operation of the
OpenAPI document that this SDK offers), ``_generated/operations.py`` (one typed method per operation, sync
and async) and ``schemas.py`` (the OpenAPI/AsyncAPI schemas as ``TypedDict``s). The types those files refer
to live here, hand-written, so a regeneration never rewrites them.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Literal, Protocol, TypeAlias

if TYPE_CHECKING:
    import httpx

#: Quoted so this module (and ``contract``, which builds on it) imports without httpx — the generator and the
#: conformance tests read the table on their own.
Timeout: TypeAlias = "float | httpx.Timeout | None"

#: Per-call extra request headers (``headers=`` on every operation), e.g. ``{"X-Creator-Id": creator_id}``.
#: The headers the SDK owns — :data:`RESERVED_HEADERS` — cannot be set this way (``ValueError``): pass
#: ``idempotency_key=`` / ``approval_id=`` / ``request_id=`` instead.
Headers: TypeAlias = Mapping[str, str] | None

#: Lower-case names of the headers the transport sets itself; ``headers=`` refuses them: authentication, the
#: idempotency key, the approval id, the request id, the user agent and the HTTP framing.
RESERVED_HEADERS: frozenset[str] = frozenset(
    {
        "authorization",
        "idempotency-key",
        "partner-approval-id",
        "x-request-id",
        "user-agent",
        "accept",
        "content-type",
        "content-length",
        "transfer-encoding",
        "host",
        "connection",
    }
)


def extra_headers(headers: Mapping[str, str] | None) -> dict[str, str]:
    """``headers=`` checked: string names and values, none of :data:`RESERVED_HEADERS` (``ValueError``)."""
    out: dict[str, str] = {}
    for name, value in (headers or {}).items():
        if not isinstance(name, str) or not isinstance(value, str):
            raise ValueError("headers= takes string header names and values")
        if name.strip().lower() in RESERVED_HEADERS:
            raise ValueError(
                f"headers= cannot set {name}: the SDK sends it (use idempotency_key=, approval_id=,"
                " request_id= or the client's options instead)"
            )
        out[name] = value
    return out


#: The OpenAPI document's access values that open an operation to applications: ``existing`` = served
#: today, ``conditional`` = behind action approval (202 APPROVAL_REQUIRED), ``exposed`` = an older word for
#: ``existing``.
SERVED_ACCESS: tuple[str, ...] = ("existing", "conditional", "exposed")


@dataclass(frozen=True)
class ParamSpec:
    """One path or query parameter: its wire ``name`` and the Python argument ``py_name``."""

    name: str
    py_name: str
    location: Literal["path", "query"]
    required: bool


@dataclass(frozen=True)
class OperationSpec:
    """One operation exactly as openapi.yaml describes it (generated; never edited by hand)."""

    operation_id: str
    method: str
    #: The OpenAPI path, placeholders named as the spec names them (``/accounts/{creatorId}``).
    path: str
    #: How the OpenAPI document opens the operation to applications: ``existing`` | ``conditional`` |
    #: ``exposed`` | ``proposed``.
    access: str
    tag: str
    #: The scopes the OpenAPI document lists for the operation — informational, the server decides.
    scopes: tuple[str, ...]
    params: tuple[ParamSpec, ...]
    #: ``json`` / ``form`` request body, or none.
    body: Literal["json", "form"] | None
    body_required: bool
    #: The spec's ``Idempotency-Key`` header: ``required`` | ``optional`` | ``None``. The same rule in all
    #: four official SDKs: a key — the caller's or an auto-generated UUID v4 — is sent ONLY when the spec
    #: declares the header; an operation without it is attempted once and never retried (a lease acquire or a
    #: handoff among them).
    idempotency: Literal["required", "optional"] | None
    success: tuple[int, ...]
    #: The success body is bytes (``application/octet-stream``), not JSON.
    binary: bool
    #: Action approval (``x-approval-scope``): ``operation`` — every call may answer ``202
    #: APPROVAL_REQUIRED``; ``fields`` — only a call that sets one of :attr:`approval_fields`; ``None`` —
    #: never.
    approval: Literal["operation", "fields"] | None = None
    approval_fields: tuple[str, ...] = ()

    @property
    def served(self) -> bool:
        """Open to applications (``existing`` / ``conditional`` / ``exposed``)."""
        return self.access in SERVED_ACCESS

    @property
    def conditional(self) -> bool:
        """Behind action approval: may answer ``202 APPROVAL_REQUIRED`` (then re-send with
        ``approval_id=``)."""
        return self.access == "conditional"

    @property
    def template(self) -> str:
        """The path as a ``str.format`` template with snake_case placeholders (``{creator_id}``)."""
        return re.sub(r"\{([^}]+)\}", lambda m: "{" + snake(m.group(1)) + "}", self.path)


def snake(name: str) -> str:
    """``creatorId`` -> ``creator_id``, ``getAiStudioImage`` -> ``get_ai_studio_image`` (the generator's)."""
    text = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", text)
    return re.sub(r"[^A-Za-z0-9_]", "_", text).lower()


@dataclass(frozen=True)
class CallOptions:
    """Per-call options of every generated operation method."""

    #: Overrides the auto-generated UUID v4 key of a mutation (reuse it when YOUR operation is re-issued).
    idempotency_key: str | None = None
    #: ``Partner-Approval-Id`` — the approval a conditional operation's ``202 APPROVAL_REQUIRED`` named.
    approval_id: str | None = None
    request_id: str | None = None
    timeout: Timeout = None
    #: Extra request headers for this call (``X-Creator-Id`` …); never one of :data:`RESERVED_HEADERS`.
    headers: Headers = None


class Transport(Protocol):
    """What :class:`~evva_partner._generated.operations.Operations` needs from the sync client."""

    def call(
        self,
        operation_id: str,
        ids: Mapping[str, str | int],
        query: Mapping[str, object] | None,
        body: object,
        options: CallOptions,
    ) -> Any: ...

    def call_bytes(
        self,
        operation_id: str,
        ids: Mapping[str, str | int],
        query: Mapping[str, object] | None,
        options: CallOptions,
    ) -> bytes: ...


class AsyncTransport(Protocol):
    """What :class:`~evva_partner._generated.operations.AsyncOperations` needs from the async client."""

    async def call(
        self,
        operation_id: str,
        ids: Mapping[str, str | int],
        query: Mapping[str, object] | None,
        body: object,
        options: CallOptions,
    ) -> Any: ...

    async def call_bytes(
        self,
        operation_id: str,
        ids: Mapping[str, str | int],
        query: Mapping[str, object] | None,
        options: CallOptions,
    ) -> bytes: ...


def query_value(value: object) -> str:
    """A query parameter on the wire: ``true``/``false`` for booleans, decimal integers, strings as is."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)
