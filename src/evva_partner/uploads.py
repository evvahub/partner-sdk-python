"""Media upload input handling: create -> PUT bytes to the returned URL -> finalize.

The create call needs the size and SHA-256 of the bytes up front (``POST /media/uploads`` refuses without
them), and storage needs a ``Content-Length`` (presigned PUTs do not accept chunked bodies). So a source is
*prepared* first:

* ``bytes`` / ``bytearray`` / ``memoryview`` — hashed in memory; replayable;
* a path (``str`` or ``os.PathLike``) — hashed by streaming the file once, then streamed again for the PUT;
  replayable (the file is reopened), never loaded into memory whole;
* a seekable binary file object — hashed from its current position, rewound, streamed; replayable;
* a non-seekable file object, an iterable of ``bytes`` (or, for the async client, an async iterable) — sent as
  a single pass. The caller MUST pass ``size_bytes`` and ``sha256``; the PUT is then not retried, because the
  bytes cannot be produced twice.

While streaming, the byte count is checked against the declared size; a mismatch aborts the upload before
finalize instead of leaving storage holding a truncated object.

The presigned URL is a bearer capability for one object: the SDK never sends its access token to it and never
logs it (the query string carries the signature).
"""

from __future__ import annotations

import hashlib
import os
from collections.abc import AsyncIterable, AsyncIterator, Callable, Iterable, Iterator
from dataclasses import dataclass
from typing import IO, Any

from .errors import UploadError

DEFAULT_CHUNK_SIZE = 1024 * 1024
_HEX64 = frozenset("0123456789abcdef")

UploadSource = bytes | bytearray | memoryview | str | os.PathLike[str] | IO[bytes] | Iterable[bytes]
AsyncUploadSource = UploadSource | AsyncIterable[bytes]

KIND_BY_PREFIX = {"image/": "image", "video/": "video", "audio/": "audio"}


def kind_for(mime_type: str) -> str:
    """The upload ``kind`` for a MIME type (``image``/``video``/``audio``)."""
    for prefix, kind in KIND_BY_PREFIX.items():
        if mime_type.lower().startswith(prefix):
            return kind
    raise ValueError(f"cannot derive an upload kind from {mime_type!r}; pass kind= explicitly")


def _part_bounds(total: int, part_size: int, part_count: int) -> None:
    if not part_size * (part_count - 1) < total <= part_size * part_count:
        raise UploadError(
            f"the MULTIPART layout ({part_count} x {part_size} bytes) does not fit {total} bytes"
        )


def iter_parts(
    chunks: Iterator[bytes], *, total: int, part_size: int, part_count: int
) -> Iterator[tuple[int, bytes]]:
    """``(part number, bytes)`` of an N-part upload: every part but the last exactly ``part_size``.

    One part is held in memory at a time — so a failed part PUT can be retried even from a single-pass source.
    """
    _part_bounds(total, part_size, part_count)
    buffer, number, sent = bytearray(), 1, 0
    for chunk in chunks:
        buffer += chunk
        while number < part_count and len(buffer) >= part_size:
            part = bytes(buffer[:part_size])
            del buffer[:part_size]
            sent += len(part)
            yield number, part
            number += 1
    if sent + len(buffer) != total:
        raise UploadError(f"source produced {sent + len(buffer)} bytes, declared {total}")
    yield number, bytes(buffer)


async def aiter_parts(
    chunks: AsyncIterator[bytes], *, total: int, part_size: int, part_count: int
) -> AsyncIterator[tuple[int, bytes]]:
    """The async twin of :func:`iter_parts`."""
    _part_bounds(total, part_size, part_count)
    buffer, number, sent = bytearray(), 1, 0
    async for chunk in chunks:
        buffer += chunk
        while number < part_count and len(buffer) >= part_size:
            part = bytes(buffer[:part_size])
            del buffer[:part_size]
            sent += len(part)
            yield number, part
            number += 1
    if sent + len(buffer) != total:
        raise UploadError(f"source produced {sent + len(buffer)} bytes, declared {total}")
    yield number, bytes(buffer)


def _check_sha256(value: str) -> str:
    lowered = value.lower()
    if len(lowered) != 64 or not set(lowered) <= _HEX64:
        raise ValueError("sha256 must be the 64-character hex digest of the bytes")
    return lowered


@dataclass
class PreparedUpload:
    size_bytes: int
    sha256: str
    #: Produces the body chunks; for a single-pass source it may be called once only.
    open_chunks: Callable[[], Iterator[bytes]] | None
    open_async_chunks: Callable[[], AsyncIterator[bytes]] | None
    replayable: bool


def _iter_file(path: str | os.PathLike[str], chunk_size: int) -> Iterator[bytes]:
    with open(path, "rb") as handle:
        while chunk := handle.read(chunk_size):
            yield chunk


def _hash_stream(chunks: Iterable[bytes]) -> tuple[int, str]:
    digest = hashlib.sha256()
    size = 0
    for chunk in chunks:
        digest.update(chunk)
        size += len(chunk)
    return size, digest.hexdigest()


def _counted(chunks: Iterator[bytes], expected: int) -> Iterator[bytes]:
    sent = 0
    for chunk in chunks:
        sent += len(chunk)
        if sent > expected:
            raise UploadError(f"upload source produced more than the declared {expected} bytes")
        yield chunk
    if sent != expected:
        raise UploadError(f"upload source produced {sent} bytes, declared {expected}")


async def _acounted(chunks: AsyncIterator[bytes], expected: int) -> AsyncIterator[bytes]:
    sent = 0
    async for chunk in chunks:
        sent += len(chunk)
        if sent > expected:
            raise UploadError(f"upload source produced more than the declared {expected} bytes")
        yield chunk
    if sent != expected:
        raise UploadError(f"upload source produced {sent} bytes, declared {expected}")


def _single_use(factory: Callable[[], Any]) -> Callable[[], Any]:
    used = False

    def once() -> Any:
        nonlocal used
        if used:
            raise UploadError("a single-pass upload source cannot be sent twice")
        used = True
        return factory()

    return once


def prepare(
    source: Any, *, size_bytes: int | None, sha256: str | None, chunk_size: int = DEFAULT_CHUNK_SIZE
) -> PreparedUpload:
    """Hash/size a source and return a body factory (the hashing pass is blocking file I/O)."""
    if chunk_size < 1:
        raise ValueError("chunk_size must be positive")
    if isinstance(source, (bytes, bytearray, memoryview)):
        data = bytes(source)
        size, digest = len(data), hashlib.sha256(data).hexdigest()
        _verify_declared(size, digest, size_bytes, sha256)

        def from_bytes() -> Iterator[bytes]:
            for offset in range(0, len(data), chunk_size):
                yield data[offset : offset + chunk_size]

        return PreparedUpload(size, digest, lambda: _counted(from_bytes(), size), None, True)

    if isinstance(source, (str, os.PathLike)):
        file_path = source
        size, digest = _hash_stream(_iter_file(file_path, chunk_size))
        _verify_declared(size, digest, size_bytes, sha256)
        return PreparedUpload(
            size, digest, lambda: _counted(_iter_file(file_path, chunk_size), size), None, True
        )

    if hasattr(source, "read"):
        handle: IO[bytes] = source
        seekable = bool(getattr(handle, "seekable", lambda: False)())
        if seekable:
            start = handle.tell()
            size, digest = _hash_stream(iter(lambda: handle.read(chunk_size), b""))
            _verify_declared(size, digest, size_bytes, sha256)

            def from_handle() -> Iterator[bytes]:
                handle.seek(start)
                return _counted(iter(lambda: handle.read(chunk_size), b""), size)

            return PreparedUpload(size, digest, from_handle, None, True)
        declared_size, declared_sha = _require_declared(size_bytes, sha256)
        return PreparedUpload(
            declared_size,
            declared_sha,
            _single_use(lambda: _counted(iter(lambda: handle.read(chunk_size), b""), declared_size)),
            None,
            False,
        )

    if isinstance(source, AsyncIterable):
        declared_size, declared_sha = _require_declared(size_bytes, sha256)
        async_source: AsyncIterable[bytes] = source
        return PreparedUpload(
            declared_size,
            declared_sha,
            None,
            _single_use(lambda: _acounted(async_source.__aiter__(), declared_size)),
            False,
        )

    if isinstance(source, Iterable):
        declared_size, declared_sha = _require_declared(size_bytes, sha256)
        iterable: Iterable[bytes] = source
        return PreparedUpload(
            declared_size,
            declared_sha,
            _single_use(lambda: _counted(iter(iterable), declared_size)),
            None,
            False,
        )

    raise TypeError("unsupported upload source; pass bytes, a path, a binary file or an iterable of bytes")


def _verify_declared(size: int, digest: str, size_bytes: int | None, sha256: str | None) -> None:
    if size_bytes is not None and size_bytes != size:
        raise ValueError(f"size_bytes={size_bytes} does not match the source ({size} bytes)")
    if sha256 is not None and _check_sha256(sha256) != digest:
        raise ValueError("sha256 does not match the source")


def _require_declared(size_bytes: int | None, sha256: str | None) -> tuple[int, str]:
    if size_bytes is None or sha256 is None:
        raise ValueError("a single-pass source needs size_bytes and sha256 (the create call requires both)")
    if size_bytes < 0:
        raise ValueError("size_bytes must be >= 0")
    return size_bytes, _check_sha256(sha256)
