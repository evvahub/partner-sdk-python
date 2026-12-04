"""Pluggable checkpoint and deduplication storage for event consumers.

Two small interfaces, so an integration can put its position and its "already handled" set wherever its
other state lives (Postgres, Redis, DynamoDB, ...):

* :class:`CheckpointStore` — ``load(consumer_id)`` / ``save(consumer_id, cursor)``: where a consumer resumes;
* :class:`DedupStore` — ``seen(event_id)`` / ``remember(event_id, ttl_seconds)``: delivery is at-least-once,
  so the same event can arrive twice (a redelivery after a crash, or once over realtime and again from the
  feed).

Async twins (:class:`AsyncCheckpointStore`, :class:`AsyncDedupStore`) exist for stores whose client is async;
the async consumer accepts either kind.

Shipped implementations:

* :class:`InMemoryCheckpointStore`, :class:`InMemoryDedupStore` — **NOT DURABLE.** Everything is lost when the
  process exits; a restart re-reads the feed from the beginning of retention (or wherever you start it) and
  re-handles events it already handled. For tests, demos and consumers whose handler is idempotent anyway.
* :class:`SQLiteStore` — durable on one host: a single SQLite file (WAL, ``synchronous=FULL``) holding both
  checkpoints and the dedup set, safe across restarts and across threads of one process. It is not shared
  between hosts; several instances need a shared store (implement the two methods over your database) or the
  server-side consumer groups (planned, not available yet).
"""

from __future__ import annotations

import sqlite3
import threading
import time
from collections import OrderedDict
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Protocol, runtime_checkable

#: Default dedup horizon: the feed's retention (7 days). An event older than this cannot be
#: redelivered by the feed, so remembering it longer buys nothing.
DEFAULT_DEDUP_TTL_SECONDS = 7 * 24 * 3600.0


@runtime_checkable
class CheckpointStore(Protocol):
    def load(self, consumer_id: str) -> str | None: ...

    def save(self, consumer_id: str, cursor: str) -> None: ...


@runtime_checkable
class DedupStore(Protocol):
    def seen(self, event_id: str) -> bool: ...

    def remember(self, event_id: str, ttl_seconds: float) -> None: ...


@runtime_checkable
class AsyncCheckpointStore(Protocol):
    def load(self, consumer_id: str) -> Awaitable[str | None]: ...

    def save(self, consumer_id: str, cursor: str) -> Awaitable[None]: ...


@runtime_checkable
class AsyncDedupStore(Protocol):
    def seen(self, event_id: str) -> Awaitable[bool]: ...

    def remember(self, event_id: str, ttl_seconds: float) -> Awaitable[None]: ...


AnyCheckpointStore = CheckpointStore | AsyncCheckpointStore
AnyDedupStore = DedupStore | AsyncDedupStore


class InMemoryCheckpointStore:
    """Checkpoints in a dict. NOT DURABLE: lost on exit (see module docstring)."""

    durable = False

    def __init__(self) -> None:
        self._cursors: dict[str, str] = {}
        self._lock = threading.Lock()

    def load(self, consumer_id: str) -> str | None:
        with self._lock:
            return self._cursors.get(consumer_id)

    def save(self, consumer_id: str, cursor: str) -> None:
        with self._lock:
            self._cursors[consumer_id] = cursor


class InMemoryDedupStore:
    """A bounded, TTL'd set of event ids. NOT DURABLE: lost on exit; oldest ids evicted at capacity."""

    durable = False

    def __init__(self, *, max_entries: int = 100_000, clock: Callable[[], float] = time.time) -> None:
        if max_entries < 1:
            raise ValueError("max_entries must be >= 1")
        self._entries: OrderedDict[str, float] = OrderedDict()
        self._max = max_entries
        self._clock = clock
        self._lock = threading.Lock()

    def seen(self, event_id: str) -> bool:
        with self._lock:
            expires = self._entries.get(event_id)
            if expires is None:
                return False
            if expires <= self._clock():
                del self._entries[event_id]
                return False
            return True

    def remember(self, event_id: str, ttl_seconds: float) -> None:
        with self._lock:
            self._entries[event_id] = self._clock() + ttl_seconds
            self._entries.move_to_end(event_id)
            while len(self._entries) > self._max:
                self._entries.popitem(last=False)


class SQLiteStore:
    """Durable checkpoints + dedup in one SQLite file. Implements both :class:`CheckpointStore` and
    :class:`DedupStore`.

    ``namespace`` separates the dedup sets of different consumers sharing a file (checkpoints are already
    keyed by consumer id). Every ``save``/``remember`` is committed before it returns.
    """

    durable = True

    def __init__(
        self,
        path: str | Path,
        *,
        namespace: str = "default",
        clock: Callable[[], float] = time.time,
        prune_every: int = 1000,
    ) -> None:
        self.path = str(path)
        self._namespace = namespace
        self._clock = clock
        self._prune_every = max(1, prune_every)
        self._writes = 0
        self._lock = threading.Lock()
        self._db = sqlite3.connect(self.path, check_same_thread=False, isolation_level=None)
        with self._lock:
            self._db.execute("PRAGMA journal_mode=WAL")
            self._db.execute("PRAGMA synchronous=FULL")
            self._db.execute(
                "CREATE TABLE IF NOT EXISTS evva_checkpoint ("
                " consumer_id TEXT PRIMARY KEY, cursor TEXT NOT NULL, updated_at REAL NOT NULL)"
            )
            self._db.execute(
                "CREATE TABLE IF NOT EXISTS evva_dedup ("
                " namespace TEXT NOT NULL, event_id TEXT NOT NULL, expires_at REAL NOT NULL,"
                " PRIMARY KEY (namespace, event_id))"
            )
            self._db.execute("CREATE INDEX IF NOT EXISTS evva_dedup_expiry ON evva_dedup (expires_at)")

    # CheckpointStore
    def load(self, consumer_id: str) -> str | None:
        with self._lock:
            row = self._db.execute(
                "SELECT cursor FROM evva_checkpoint WHERE consumer_id = ?", (consumer_id,)
            ).fetchone()
        return None if row is None else str(row[0])

    def save(self, consumer_id: str, cursor: str) -> None:
        with self._lock:
            self._db.execute(
                "INSERT INTO evva_checkpoint (consumer_id, cursor, updated_at) VALUES (?, ?, ?)"
                " ON CONFLICT(consumer_id) DO UPDATE"
                " SET cursor = excluded.cursor, updated_at = excluded.updated_at",
                (consumer_id, cursor, self._clock()),
            )

    # DedupStore
    def seen(self, event_id: str) -> bool:
        with self._lock:
            row = self._db.execute(
                "SELECT expires_at FROM evva_dedup WHERE namespace = ? AND event_id = ?",
                (self._namespace, event_id),
            ).fetchone()
        return row is not None and float(row[0]) > self._clock()

    def remember(self, event_id: str, ttl_seconds: float) -> None:
        now = self._clock()
        with self._lock:
            self._db.execute(
                "INSERT INTO evva_dedup (namespace, event_id, expires_at) VALUES (?, ?, ?)"
                " ON CONFLICT(namespace, event_id) DO UPDATE SET expires_at = excluded.expires_at",
                (self._namespace, event_id, now + ttl_seconds),
            )
            self._writes += 1
            if self._writes % self._prune_every == 0:
                self._db.execute("DELETE FROM evva_dedup WHERE expires_at <= ?", (now,))

    def close(self) -> None:
        with self._lock:
            self._db.close()

    def __enter__(self) -> SQLiteStore:
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()
