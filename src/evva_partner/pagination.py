"""Pagination: one :class:`Page` per request, and iterators that walk every page.

Cursor paging: a page is ``{<items key>: [...], nextCursor: str | null, hasMore?: bool}`` (``newer``
instead of ``nextCursor`` on ``listMessagesAfter``). Iteration stops when the server returns no next cursor
or ``hasMore: false``; a cursor that does not advance is an error rather than an infinite loop.

Offset paging (``skip`` + ``take``): a page is ``{<items key>: [...], total?: int}``. Each next page starts
after the items received so far; iteration stops at an empty page, at ``total``, or at a page shorter than
``take``.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Awaitable, Callable, Iterator
from dataclasses import dataclass, field
from typing import Any, Generic, TypeVar, cast

from . import contract
from .errors import EvvaError

T = TypeVar("T")


@dataclass(frozen=True)
class Page(Generic[T]):
    items: list[T]
    next_cursor: str | None
    has_more: bool
    raw: dict[str, Any] = field(repr=False, default_factory=dict)
    #: Offset paging: the ``total`` the page reports (``None`` when it reports none).
    total: int | None = None

    @property
    def is_last(self) -> bool:
        return self.next_cursor is None or not self.has_more


def parse_page(body: Any, items_key: str, next_key: str = contract.F_NEXT_CURSOR) -> Page[Any]:
    """One page: the ``items_key`` list, the next cursor from ``next_key``, ``hasMore`` and ``total``."""
    if not isinstance(body, dict):
        raise EvvaError("expected a JSON object page")
    raw_items = body.get(items_key)
    items = list(raw_items) if isinstance(raw_items, list) else []
    cursor = body.get(next_key)
    next_cursor = cursor if isinstance(cursor, str) and cursor else None
    # openapi keyset pages carry {<items>, nextCursor (null on the last page), hasMore?}. Decision: without
    #   `hasMore`, a present `nextCursor` means "there is more".
    raw_has_more = body.get(contract.F_HAS_MORE)
    has_more = bool(raw_has_more) if isinstance(raw_has_more, bool) else next_cursor is not None
    raw_total = body.get("total")
    total = raw_total if isinstance(raw_total, int) and not isinstance(raw_total, bool) else None
    return Page(
        items=items,
        next_cursor=next_cursor,
        has_more=has_more,
        raw=cast("dict[str, Any]", body),
        total=total,
    )


def _offset_next(page: Page[Any], offset: int, take: int | None) -> int | None:
    """The ``skip`` of the page after ``page`` (which started at ``offset``), or ``None`` when it was the
    last."""
    received = len(page.items)
    if received == 0:
        return None
    following = offset + received
    if page.total is not None and following >= page.total:
        return None
    if take is not None and received < take:
        return None
    return following


class Paginator(Generic[T]):
    """Iterate items across pages (sync). ``for item in paginator`` or ``for page in paginator.pages()``."""

    def __init__(self, fetch: Callable[[str | None], Page[T]], start_cursor: str | None = None) -> None:
        self._fetch = fetch
        self._start = start_cursor

    def pages(self) -> Iterator[Page[T]]:
        cursor = self._start
        while True:
            page = self._fetch(cursor)
            yield page
            if page.is_last:
                return
            if page.next_cursor == cursor:
                raise EvvaError("pagination cursor did not advance")
            cursor = page.next_cursor

    def __iter__(self) -> Iterator[T]:
        for page in self.pages():
            yield from page.items


class AsyncPaginator(Generic[T]):
    """Iterate items across pages (async). ``async for item in paginator``."""

    def __init__(
        self, fetch: Callable[[str | None], Awaitable[Page[T]]], start_cursor: str | None = None
    ) -> None:
        self._fetch = fetch
        self._start = start_cursor

    async def pages(self) -> AsyncIterator[Page[T]]:
        cursor = self._start
        while True:
            page = await self._fetch(cursor)
            yield page
            if page.is_last:
                return
            if page.next_cursor == cursor:
                raise EvvaError("pagination cursor did not advance")
            cursor = page.next_cursor

    async def __aiter__(self) -> AsyncIterator[T]:
        async for page in self.pages():
            for item in page.items:
                yield item


class OffsetPaginator(Generic[T]):
    """Iterate items across ``skip``/``take`` pages (sync): ``for item in paginator`` or
    ``paginator.pages()``.

    ``fetch(skip)`` asks for one page (``None`` on the first page when no ``skip`` was given: the server's
    default, 0).
    """

    def __init__(
        self, fetch: Callable[[int | None], Page[T]], skip: int | None = None, take: int | None = None
    ) -> None:
        self._fetch = fetch
        self._skip = skip
        self._take = take

    def pages(self) -> Iterator[Page[T]]:
        skip = self._skip
        while True:
            page = self._fetch(skip)
            yield page
            following = _offset_next(page, skip or 0, self._take)
            if following is None:
                return
            skip = following

    def __iter__(self) -> Iterator[T]:
        for page in self.pages():
            yield from page.items


class AsyncOffsetPaginator(Generic[T]):
    """Iterate items across ``skip``/``take`` pages (async). ``async for item in paginator``."""

    def __init__(
        self,
        fetch: Callable[[int | None], Awaitable[Page[T]]],
        skip: int | None = None,
        take: int | None = None,
    ) -> None:
        self._fetch = fetch
        self._skip = skip
        self._take = take

    async def pages(self) -> AsyncIterator[Page[T]]:
        skip = self._skip
        while True:
            page = await self._fetch(skip)
            yield page
            following = _offset_next(page, skip or 0, self._take)
            if following is None:
                return
            skip = following

    async def __aiter__(self) -> AsyncIterator[T]:
        async for page in self.pages():
            for item in page.items:
                yield item
