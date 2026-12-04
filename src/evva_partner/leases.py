"""Conversation leases — the pieces the sync and the async ``Leases.hold`` share.

The rules (as in contract.LEASE_* and in the TypeScript SDK): lease 60 s by default, 15-300 s accepted,
automatic renewal by the SDK, stale-owner protection by fencing, a person can always take over; pauses and
leases are per conversation only, and applications serve many conversations in parallel.

* :func:`lease_ttl_seconds` — the TTL the SDK sends: 60 s by default, 15-300 s accepted (the server clamps
  too).
* :class:`HeldLease` — the live view of one held lease: the CURRENT fencing token (a decimal string, passed
  back verbatim), when it should be renewed (a third of the granted life), and whether it was lost.
* :class:`LeaseRegistry` — every lease a client holds, by conversation, so that :meth:`observe` can route the
  ``lease.lost`` event to the hold it names. Many leases at once; there is no creator- or agency-wide lock.
"""

from __future__ import annotations

import time
from datetime import datetime
from typing import Any, Generic, Protocol, TypeVar

from . import contract
from ._ops import Op, fenced_tokens
from .errors import ConfigurationError, LeaseLostError
from .events.model import Event
from .models import Lease

#: The refusals of a fenced write that end the hold whose token it carried: the token is no
#: longer the lease's (``STALE_FENCING_TOKEN``) or someone else holds the conversation now (``LEASE_HELD``).
#: Later writes under that hold are refused locally (``LeaseLostError``) and no release is sent for it.
LEASE_LOSING_CODES: frozenset[str] = frozenset({"STALE_FENCING_TOKEN", "LEASE_HELD"})


def lease_ttl_seconds(ttl_seconds: int | None) -> int:
    """The allowed lease TTL: 15-300 s, default 60 — refused before a request otherwise."""
    ttl = contract.LEASE_DEFAULT_TTL_SECONDS if ttl_seconds is None else ttl_seconds
    if (
        isinstance(ttl, bool)
        or not isinstance(ttl, int)
        or not contract.LEASE_MIN_TTL_SECONDS <= ttl <= contract.LEASE_MAX_TTL_SECONDS
    ):
        raise ConfigurationError(
            f"ttl_seconds must be an integer from {contract.LEASE_MIN_TTL_SECONDS} "
            f"to {contract.LEASE_MAX_TTL_SECONDS}"
        )
    return ttl


def _expires_at(lease: Lease) -> float | None:
    raw = lease.get("expiresAt")
    if not isinstance(raw, str):
        return None
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


class _Flag(Protocol):
    def set(self) -> None: ...

    def is_set(self) -> bool: ...


F = TypeVar("F", bound=_Flag)


class HeldLease(Generic[F]):
    """One lease held by ``Leases.hold``. ``lost`` is a :class:`threading.Event` (sync) or an
    :class:`asyncio.Event` (async): it is set when a renewal was refused (409), when a write under its token
    was refused ``409 STALE_FENCING_TOKEN`` / ``LEASE_HELD``, when :meth:`LeaseRegistry.observe` saw its
    ``lease.lost``, or when it lapsed while renewals kept failing — the SDK then refuses further writes under
    it locally (``LeaseLostError``) and sends no release for it.
    """

    def __init__(
        self, creator_id: str, conversation_id: str, lease: Lease, lost: F, ttl_seconds: int
    ) -> None:
        self.creator_id = creator_id
        self.conversation_id = conversation_id
        self.lost = lost
        self.lost_error: LeaseLostError | None = None
        self._lease = lease
        self._ttl = ttl_seconds

    @property
    def current(self) -> Lease:
        return self._lease

    @property
    def fencing_token(self) -> str:
        """The CURRENT token — send it with every message made under the lease."""
        return str(self._lease.get("fencingToken", ""))

    @property
    def is_lost(self) -> bool:
        return self.lost.is_set()

    def raise_if_lost(self) -> None:
        if self.lost_error is not None:
            raise self.lost_error

    def update(self, lease: Lease) -> None:
        if not self.is_lost:
            self._lease = lease

    def lose(self, error: LeaseLostError) -> None:
        if self.lost_error is None:
            self.lost_error = error
            self.lost.set()

    def expired(self, now: float | None = None) -> bool:
        end = _expires_at(self._lease)
        return end is not None and end <= (time.time() if now is None else now)

    def next_renewal(self, renew_every: float | None, now: float | None = None) -> float:
        """Seconds until the next renewal: ``renew_every``, else a third of the granted life (at least 0.5
        s)."""
        if renew_every is not None:
            return max(0.02, renew_every)
        end = _expires_at(self._lease)
        remaining = self._ttl if end is None else end - (time.time() if now is None else now)
        return max(0.5, remaining * contract.LEASE_RENEW_FRACTION)


class LeaseRegistry:
    """Every lease a client holds, by conversation id."""

    def __init__(self) -> None:
        self._holds: dict[str, set[HeldLease[Any]]] = {}

    def add(self, held: HeldLease[Any]) -> None:
        self._holds.setdefault(held.conversation_id, set()).add(held)

    def remove(self, held: HeldLease[Any]) -> None:
        holds = self._holds.get(held.conversation_id)
        if holds is not None:
            holds.discard(held)
            if not holds:
                del self._holds[held.conversation_id]

    def token_for(self, creator_id: str, conversation_id: str) -> str | None:
        """The CURRENT fencing token of the lease this client holds on the conversation, or ``None`` when it
        holds none. A lease that was lost raises its :class:`LeaseLostError` instead: under a lease a send or
        an edit always carries the current token and is never sent without one."""
        holds = [h for h in self._holds.get(conversation_id, ()) if h.creator_id == creator_id]
        if not holds:
            return None
        live = [h for h in holds if not h.is_lost]
        if not live:
            holds[0].raise_if_lost()
            raise LeaseLostError(conversation_id, "LEASE_LOST")
        return live[0].fencing_token

    def refused(self, creator_id: str, conversation_id: str, token: str, code: str | None) -> bool:
        """A fenced write under ``token`` was refused with ``code``: a :data:`LEASE_LOSING_CODES` refusal
        marks the hold that token belongs to LOST (tokens are opaque: compared for equality only, never by
        size)."""
        if code not in LEASE_LOSING_CODES:
            return False
        ended = False
        for held in list(self._holds.get(conversation_id, ())):
            if held.creator_id == creator_id and held.fencing_token == token:
                held.lose(LeaseLostError(conversation_id, code))
                ended = True
        return ended

    def note_refusal(self, op: Op, code: str | None) -> None:
        """``op`` (a fenced write) was refused as a whole with ``code``."""
        for _, creator_id, conversation_id, token in fenced_tokens(op):
            self.refused(creator_id, conversation_id, token, code)

    def note_bulk_result(self, op: Op, result: Any) -> None:
        """A bulk send's per-item refusals (``{items: [{index, status, error?: {code}}]}``) end the holds
        whose tokens those items carried, exactly as a refused single send does."""
        rows = result.get(contract.F_ITEMS) if isinstance(result, dict) else None
        if not isinstance(rows, list):
            return
        codes: dict[int, str] = {}
        for row in rows:
            error = row.get("error") if isinstance(row, dict) else None
            index = row.get("index") if isinstance(row, dict) else None
            code = error.get("code") if isinstance(error, dict) else None
            if isinstance(index, int) and isinstance(code, str):
                codes[index] = code
        for index, creator_id, conversation_id, token in fenced_tokens(op):
            if index is not None and index in codes:
                self.refused(creator_id, conversation_id, token, codes[index])

    def observe(self, event: Event) -> bool:
        """Route ``lease.lost`` to the hold it names (conversation, creator and — when sent — token)."""
        if event.type != contract.EVENT_LEASE_LOST:
            return False
        conversation_id = event.data.get("conversationId")
        if not isinstance(conversation_id, str):
            return False
        token = event.data.get("fencingToken")
        reason = event.data.get("reason")
        ended = False
        for held in list(self._holds.get(conversation_id, ())):
            if event.creator_id is not None and event.creator_id != held.creator_id:
                continue
            if token is not None and str(token) != held.fencing_token:
                continue
            held.lose(LeaseLostError(conversation_id, reason if isinstance(reason, str) else "LEASE_LOST"))
            ended = True
        return ended
