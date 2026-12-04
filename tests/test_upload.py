from __future__ import annotations

import hashlib
import io
from collections.abc import AsyncIterator, Iterator
from pathlib import Path
from typing import Any

import pytest

from evva_partner import AsyncEvvaPartnerClient, EvvaPartnerClient, UploadError
from mock_http import MockServer, Recorded, Resp

ACC = "/partner/v1/accounts/cr_1"
CREATE = f"{ACC}/media/uploads"
FINALIZE = f"{ACC}/media/uploads/us_1/finalize"
STORAGE = "/storage/vault/obj-1"


def install(server: MockServer, *, put: Any = None, method: str = "PUT", url: str | None = None) -> None:
    def created(req: Recorded) -> Resp:
        body = req.json
        return Resp(
            201,
            {
                "uploadSession": {
                    "id": "us_1",
                    "kind": body["kind"],
                    "mimeType": body["mimeType"],
                    "sizeBytes": body["sizeBytes"],
                    "expiresAt": "2026-12-01T11:00:00.000Z",
                },
                "upload": {
                    "method": method,
                    "url": url or f"{server.url}{STORAGE}?X-Amz-Signature=sig123",
                    "headers": {"Content-Type": body["mimeType"]},
                    "expiresInSec": 900,
                },
            },
        )

    server.on("POST", CREATE, created)
    server.on("PUT", STORAGE, put or Resp(200, {}))
    server.on(
        "POST",
        FINALIZE,
        Resp(201, {"asset": {"id": "ma_1", "kind": "image", "status": "PROCESSING"}, "replayed": False}),
    )


def assert_put(server: MockServer, data: bytes, *, calls: int = 1) -> None:
    puts = server.calls("PUT", STORAGE)
    assert len(puts) == calls
    for put in puts:
        assert put.body == data
        assert put.header("authorization") is None  # the access token never goes to storage
        assert put.header("content-length") == str(len(data))
        assert put.header("transfer-encoding") is None
        assert put.header("content-type") == "image/png"
        assert put.query == {"X-Amz-Signature": "sig123"}


def test_upload_bytes_create_put_finalize(server: MockServer, client: EvvaPartnerClient) -> None:
    install(server)
    data = b"\x89PNG" + bytes(range(256)) * 10
    result = client.media.upload("cr_1", data, mime_type="image/png", library="private")
    assert result.asset["id"] == "ma_1"
    assert result.upload_session_id == "us_1"
    assert result.replayed is False
    (create,) = server.calls("POST", CREATE)
    assert create.json == {
        "kind": "image",
        "mimeType": "image/png",
        "sizeBytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "library": "private",
    }
    assert create.header("authorization") == "Bearer evpa_test_tok1"
    assert_put(server, data)
    (finalize,) = server.calls("POST", FINALIZE)
    # createUploadSession / finalizeUploadSession declare no Idempotency-Key: each is attempted once.
    assert create.header("idempotency-key") is None
    assert finalize.header("idempotency-key") is None


def test_upload_from_a_path_streams_in_chunks(
    server: MockServer, client: EvvaPartnerClient, tmp_path: Path
) -> None:
    install(server)
    data = (b"0123456789abcdef" * 65536) * 3 + b"tail"  # ~3 MiB
    path = tmp_path / "clip.png"
    path.write_bytes(data)
    client.media.upload("cr_1", path, mime_type="image/png", chunk_size=256 * 1024)
    assert_put(server, data)
    assert server.calls("POST", CREATE)[0].json["sha256"] == hashlib.sha256(data).hexdigest()


def test_upload_from_a_seekable_file_starts_at_its_position(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    install(server)
    handle = io.BytesIO(b"HEADERpayload-bytes")
    handle.seek(6)
    client.media.upload("cr_1", handle, mime_type="image/png")
    assert_put(server, b"payload-bytes")


def test_replayable_source_put_is_retried(server: MockServer, client: EvvaPartnerClient) -> None:
    install(server, put=None)
    server.on("PUT", STORAGE, Resp(503, body=b"<Error>SlowDown</Error>"), Resp(200, {}))
    data = b"retry-me" * 100
    client.media.upload("cr_1", data, mime_type="image/png")
    assert_put(server, data, calls=2)


def test_single_pass_source_needs_size_and_hash(server: MockServer, client: EvvaPartnerClient) -> None:
    install(server)
    chunks = [b"abc", b"def", b"ghi"]
    data = b"".join(chunks)
    with pytest.raises(ValueError, match="size_bytes and sha256"):
        client.media.upload("cr_1", iter(chunks), mime_type="image/png")
    client.media.upload(
        "cr_1",
        iter(chunks),
        mime_type="image/png",
        size_bytes=len(data),
        sha256=hashlib.sha256(data).hexdigest(),
    )
    assert_put(server, data)


def test_single_pass_source_is_not_retried(server: MockServer, client: EvvaPartnerClient) -> None:
    install(server)
    server.on("PUT", STORAGE, Resp(503, {}), Resp(200, {}))
    data = b"once"
    with pytest.raises(UploadError, match="HTTP 503"):
        client.media.upload(
            "cr_1", iter([data]), mime_type="image/png", size_bytes=4, sha256=hashlib.sha256(data).hexdigest()
        )
    assert len(server.calls("PUT", STORAGE)) == 1
    assert server.calls("POST", FINALIZE) == []


def test_source_shorter_than_declared_aborts_before_finalize(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    install(server)

    def short() -> Iterator[bytes]:
        yield b"only-this"

    with pytest.raises(UploadError, match="declared"):
        client.media.upload("cr_1", short(), mime_type="image/png", size_bytes=100, sha256="a" * 64)
    assert server.calls("POST", FINALIZE) == []


def test_declared_values_must_match_a_hashable_source(server: MockServer, client: EvvaPartnerClient) -> None:
    install(server)
    with pytest.raises(ValueError, match="sha256 does not match"):
        client.media.upload("cr_1", b"abc", mime_type="image/png", sha256="0" * 64)
    with pytest.raises(ValueError, match="size_bytes"):
        client.media.upload("cr_1", b"abc", mime_type="image/png", size_bytes=4)
    with pytest.raises(ValueError, match="upload kind"):
        client.media.upload("cr_1", b"abc", mime_type="application/pdf")
    assert server.calls("POST", CREATE) == []


def test_unexpected_upload_descriptors_are_refused(server: MockServer, client: EvvaPartnerClient) -> None:
    install(server, method="POST_FORM")
    with pytest.raises(UploadError, match="unsupported upload method"):
        client.media.upload("cr_1", b"abc", mime_type="image/png")
    install(server, method="MULTIPART")  # a MULTIPART answer without partSizeBytes / partCount
    with pytest.raises(UploadError, match="partSizeBytes"):
        client.media.upload("cr_1", b"abc", mime_type="image/png")
    install(server, url="http://storage.example.com/obj?sig=1")
    with pytest.raises(UploadError, match="non-https"):
        client.media.upload("cr_1", b"abc", mime_type="image/png")
    assert server.calls("PUT", STORAGE) == []


async def test_async_upload_from_an_async_iterable_and_a_path(
    server: MockServer, aclient: AsyncEvvaPartnerClient, tmp_path: Path
) -> None:
    install(server)
    data = b"async-bytes" * 1000

    async def produce() -> AsyncIterator[bytes]:
        for offset in range(0, len(data), 4096):
            yield data[offset : offset + 4096]

    result = await aclient.media.upload(
        "cr_1",
        produce(),
        mime_type="image/png",
        size_bytes=len(data),
        sha256=hashlib.sha256(data).hexdigest(),
    )
    assert result.asset["id"] == "ma_1"
    path = tmp_path / "a.png"
    path.write_bytes(data)
    await aclient.media.upload("cr_1", str(path), mime_type="image/png", chunk_size=1000)
    assert_put(server, data, calls=2)


# ── multipart (signUploadParts / abortUploadSession) ──────────────────────────────────────────────────

SIGN = f"{ACC}/media/uploads/us_1/parts"
ABORT = f"{ACC}/media/uploads/us_1/abort"
PART = "/storage/vault/part"


def install_multipart(
    server: MockServer, *, part_size: int, part_count: int, fail_part: int | None = None
) -> None:
    def created(req: Recorded) -> Resp:
        body = req.json
        assert body["supportsResumable"] is True
        return Resp(
            201,
            {
                "uploadSession": {
                    "id": "us_1",
                    "kind": body["kind"],
                    "mimeType": body["mimeType"],
                    "sizeBytes": body["sizeBytes"],
                    "expiresAt": "2026-12-01T11:00:00.000Z",
                },
                "upload": {
                    "method": "MULTIPART",
                    "partSizeBytes": part_size,
                    "partCount": part_count,
                    "maxConcurrency": 4,
                },
                "library": "public",
            },
        )

    def sign(req: Recorded) -> Resp:
        numbers = req.json["partNumbers"]
        assert 1 <= len(numbers) <= 64
        return Resp(
            200,
            {
                "parts": [
                    {
                        "partNumber": n,
                        "url": f"{server.url}{PART}{n}?X-Amz-Signature=s{n}",
                        "expiresInSec": 900,
                    }
                    for n in numbers
                ]
            },
        )

    server.on("POST", CREATE, created)
    server.on("POST", SIGN, sign)
    server.on("POST", ABORT, Resp(204))
    for n in range(1, part_count + 1):
        server.on("PUT", f"{PART}{n}", Resp(500, {}) if n == fail_part else Resp(200, {}))
    server.on(
        "POST",
        FINALIZE,
        Resp(201, {"asset": {"id": "ma_9", "kind": "video", "status": "PROCESSING"}, "replayed": False}),
    )


def parts_sent(server: MockServer, part_count: int) -> list[bytes]:
    out = []
    for n in range(1, part_count + 1):
        calls = server.calls("PUT", f"{PART}{n}")
        assert calls, f"part {n} was not uploaded"
        assert calls[-1].header("authorization") is None
        assert calls[-1].header("content-length") == str(len(calls[-1].body))
        assert calls[-1].query == {"X-Amz-Signature": f"s{n}"}
        out.append(calls[-1].body)
    return out


def test_a_multipart_session_uploads_every_part_then_finalizes(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    data = bytes(range(256)) * 3 + b"tail"  # 772 bytes -> 7 parts of 128, the last 4 bytes
    install_multipart(server, part_size=128, part_count=7)

    def single_pass() -> Iterator[bytes]:  # a one-shot source: parts are buffered, so each is retryable
        for offset in range(0, len(data), 100):
            yield data[offset : offset + 100]

    result = client.media.upload(
        "cr_1",
        single_pass(),
        mime_type="video/mp4",
        size_bytes=len(data),
        sha256=hashlib.sha256(data).hexdigest(),
        resumable=True,
    )
    assert result.asset["id"] == "ma_9"
    parts = parts_sent(server, 7)
    assert b"".join(parts) == data
    assert [len(p) for p in parts] == [128] * 6 + [4]
    signs = server.calls("POST", SIGN)
    assert [s.json["partNumbers"] for s in signs] == [[1, 2, 3, 4, 5, 6, 7]]  # one batch of up to 64
    assert len({s.header("idempotency-key") for s in signs}) == len(signs)
    assert len(server.calls("POST", FINALIZE)) == 1
    assert server.calls("POST", ABORT) == []


def test_part_numbers_are_signed_in_batches_of_64(server: MockServer, client: EvvaPartnerClient) -> None:
    data = b"x" * 130
    install_multipart(server, part_size=2, part_count=65)
    client.media.upload("cr_1", data, mime_type="video/mp4", resumable=True)
    assert [len(s.json["partNumbers"]) for s in server.calls("POST", SIGN)] == [64, 1]
    assert b"".join(parts_sent(server, 65)) == data


def test_a_failed_part_aborts_the_session(server: MockServer, client: EvvaPartnerClient) -> None:
    install_multipart(server, part_size=4, part_count=3, fail_part=2)
    with pytest.raises(UploadError, match="HTTP 500"):
        client.media.upload("cr_1", b"0123456789", mime_type="video/mp4", resumable=True)
    assert len(server.calls("PUT", f"{PART}2")) == 3  # the buffered part was retried within the policy
    assert server.calls("PUT", f"{PART}3") == []
    assert len(server.calls("POST", ABORT)) == 1
    assert server.calls("POST", FINALIZE) == []


def test_a_layout_that_cannot_hold_the_bytes_is_refused(
    server: MockServer, client: EvvaPartnerClient
) -> None:
    install_multipart(server, part_size=4, part_count=2)  # 8 bytes at most, 10 declared
    with pytest.raises(UploadError, match="does not fit"):
        client.media.upload("cr_1", b"0123456789", mime_type="video/mp4", resumable=True)
    assert len(server.calls("POST", ABORT)) == 1


async def test_async_multipart_upload(server: MockServer, aclient: AsyncEvvaPartnerClient) -> None:
    data = b"async-multipart-" * 20  # 320 bytes -> 3 parts of 128, 128, 64
    install_multipart(server, part_size=128, part_count=3)

    async def produce() -> AsyncIterator[bytes]:
        for offset in range(0, len(data), 50):
            yield data[offset : offset + 50]

    result = await aclient.media.upload(
        "cr_1",
        produce(),
        mime_type="video/mp4",
        size_bytes=len(data),
        sha256=hashlib.sha256(data).hexdigest(),
        resumable=True,
    )
    assert result.asset["id"] == "ma_9"
    assert b"".join(parts_sent(server, 3)) == data
