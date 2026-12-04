"""A mock realtime server that speaks the platform's frame protocol over a real local WebSocket.

It validates every client frame the way the server does (envelope fields, frameId charset, canonical
``sentAt``, client-only types, ``seq`` only with a channel) and records it, so tests assert the wire.
Per-connection behaviour is scripted with ``script(conn)``, which runs after the first ``subscribed`` reply.
"""

from __future__ import annotations

import asyncio
import contextlib
import itertools
import json
import re
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from websockets.asyncio.server import Server, ServerConnection, serve
from websockets.exceptions import ConnectionClosed
from websockets.http11 import Request, Response

FRAME_ID = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
INSTANT = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$")
CLIENT_TYPES = {"hello", "subscribe", "unsubscribe", "ping", "ack"}


def now_instant() -> str:
    moment = datetime.now(UTC)
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + f"{moment.microsecond // 1000:03d}Z"


class ProtocolViolation(Exception):
    pass


def validate_client_frame(frame: Any) -> dict[str, Any]:
    if not isinstance(frame, dict):
        raise ProtocolViolation("not an object")
    for key in ("protocolVersion", "type", "frameId", "sentAt", "channel", "seq", "correlationId", "payload"):
        if key not in frame:
            raise ProtocolViolation(f"missing {key}")
    if frame["protocolVersion"] != 1:
        raise ProtocolViolation("protocolVersion")
    if frame["type"] not in CLIENT_TYPES:
        raise ProtocolViolation(f"type {frame['type']}")
    if not FRAME_ID.match(frame["frameId"]):
        raise ProtocolViolation("frameId")
    if not INSTANT.match(frame["sentAt"]):
        raise ProtocolViolation("sentAt")
    if frame["seq"] is not None and frame["channel"] is None:
        raise ProtocolViolation("seq without channel")
    if not isinstance(frame["payload"], dict):
        raise ProtocolViolation("payload")
    return frame


@dataclass
class Conn:
    ws: ServerConnection
    path: str
    headers: dict[str, str]
    connection_ref: str = field(default_factory=lambda: str(uuid.uuid4()))
    hello: dict[str, Any] | None = None
    frames: list[dict[str, Any]] = field(default_factory=list)
    acks: list[tuple[str, int]] = field(default_factory=list)
    subscribed: list[str] = field(default_factory=list)
    _ids: Any = field(default_factory=lambda: itertools.count(1))
    _ack_changed: asyncio.Event = field(default_factory=asyncio.Event)

    def frame(
        self,
        frame_type: str,
        payload: dict[str, Any],
        *,
        channel: str | None = None,
        seq: int | None = None,
        frame_id: str | None = None,
    ) -> str:
        return json.dumps(
            {
                "protocolVersion": 1,
                "type": frame_type,
                "frameId": frame_id or f"s-{next(self._ids)}",
                "sentAt": now_instant(),
                "channel": channel,
                "seq": seq,
                "correlationId": None,
                "payload": payload,
                "futureField": "ignored by clients",
            }
        )

    async def send_event(self, channel: str, seq: int | None, payload: dict[str, Any]) -> None:
        await self.ws.send(self.frame("event", payload, channel=channel, seq=seq))

    async def send_error(self, code: str, detail: str, *, channel: str | None = None) -> None:
        await self.ws.send(self.frame("error", {"code": code, "detail": detail}, channel=channel))

    async def close(self, code: int, reason: str = "") -> None:
        await self.ws.close(code=code, reason=reason)

    async def wait_ack(self, channel: str, seq: int, timeout: float = 5.0) -> None:
        async def until() -> None:
            while (channel, seq) not in self.acks:
                self._ack_changed.clear()
                await self._ack_changed.wait()

        await asyncio.wait_for(until(), timeout)


Script = Callable[[Conn], Awaitable[None]]


class MockRealtimeServer:
    def __init__(self) -> None:
        self.connections: list[Conn] = []
        self.accept_credential: Callable[[str], bool] = lambda credential: credential.startswith("evpa_test_")
        self.grant: Callable[[str], bool] = lambda channel: True
        #: Decides the welcome `resume` block from the hello's resume request (None = not asked).
        self.resume_policy: Callable[[Conn, dict[str, Any] | None], dict[str, Any]] = self.default_resume
        self.scripts: list[Script] = []
        self.violations: list[str] = []
        self.respond_to_ping = True
        #: HTTP refusals of the next upgrades, consumed one per attempt: ``(status, headers)`` (503 +
        #: Retry-After when the realtime capacity is full). Empty = accept.
        self.upgrade_refusals: list[tuple[int, dict[str, str]]] = []
        #: ``retryAfterSeconds`` of the next hellos refused as SUBSCRIPTION_LIMIT_EXCEEDED (then close 1001), as the
        #: live server answers when the application already holds its maximum number of connections.
        self.hello_limit_refusals: list[int] = []
        self.upgrade_attempts = 0
        self._server: Server | None = None
        self.url = ""
        self._known_refs: set[str] = set()

    def default_resume(self, conn: Conn, request: dict[str, Any] | None) -> dict[str, Any]:
        if request is None:
            return {"attempted": False, "ok": False}
        if request.get("token") in self._known_refs:
            return {
                "attempted": True,
                "ok": True,
                "channels": [c["channel"] for c in request.get("cursors", [])],
            }
        return {"attempted": True, "ok": False, "reason": "unknown_token"}

    async def start(self) -> MockRealtimeServer:
        self._server = await serve(self._handler, "127.0.0.1", 0, process_request=self._process_request)
        port = next(iter(self._server.sockets)).getsockname()[1]
        self.url = f"ws://127.0.0.1:{port}/realtime"
        return self

    def _process_request(self, connection: ServerConnection, request: Request) -> Response | None:
        self.upgrade_attempts += 1
        if not self.upgrade_refusals:
            return None
        status, headers = self.upgrade_refusals.pop(0)
        response = connection.respond(status, "realtime capacity exhausted\n")
        for name, value in headers.items():
            response.headers[name] = value
        return response

    async def stop(self) -> None:
        if self._server is not None:
            self._server.close()
            await self._server.wait_closed()

    async def _handler(self, ws: ServerConnection) -> None:
        request = ws.request
        assert request is not None
        conn = Conn(ws=ws, path=request.path, headers={k.lower(): v for k, v in request.headers.raw_items()})
        self.connections.append(conn)
        script_task: asyncio.Task[None] | None = None
        try:
            if "?" in conn.path:
                await ws.close(code=4400, reason="query string refused")
                return
            raw = await ws.recv()
            if not isinstance(raw, str):
                await ws.close(code=4400, reason="binary")
                return
            try:
                hello = validate_client_frame(json.loads(raw))
            except (ProtocolViolation, ValueError) as exc:
                self.violations.append(str(exc))
                await ws.close(code=4400, reason="protocol violation")
                return
            conn.hello = hello
            conn.frames.append(hello)
            if hello["type"] != "hello":
                await ws.close(code=4400, reason="expected hello")
                return
            credential = hello["payload"].get("credential")
            if self.hello_limit_refusals:
                await ws.send(
                    conn.frame(
                        "error",
                        {
                            "code": "SUBSCRIPTION_LIMIT_EXCEEDED",
                            "detail": "connection limit reached",
                            "retryAfterSeconds": self.hello_limit_refusals.pop(0),
                        },
                        frame_id=hello["frameId"],
                    )
                )
                await ws.close(code=1001, reason="SERVER_SHUTDOWN")
                return
            if not isinstance(credential, str) or not self.accept_credential(credential):
                await ws.send(
                    conn.frame(
                        "error", {"code": "UNAUTHENTICATED", "detail": "no"}, frame_id=hello["frameId"]
                    )
                )
                await ws.close(code=4401, reason="UNAUTHENTICATED")
                return
            resume = self.resume_policy(conn, hello["payload"].get("resume"))
            self._known_refs.add(conn.connection_ref)
            await ws.send(
                conn.frame(
                    "welcome",
                    {
                        "connectionRef": conn.connection_ref,
                        "protocolVersion": 1,
                        "transport": "websocket",
                        "resume": resume,
                    },
                    frame_id=hello["frameId"],
                )
            )
            scripted = False
            async for message in ws:
                if not isinstance(message, str):
                    await ws.close(code=4400, reason="binary")
                    return
                try:
                    frame = validate_client_frame(json.loads(message))
                except (ProtocolViolation, ValueError) as exc:
                    self.violations.append(str(exc))
                    await ws.close(code=4400, reason="protocol violation")
                    return
                conn.frames.append(frame)
                if frame["type"] == "subscribe":
                    channels = frame["payload"].get("channels", [])
                    granted = [c for c in channels if self.grant(c)]
                    denied = [c for c in channels if not self.grant(c)]
                    conn.subscribed.extend(granted)
                    await ws.send(
                        conn.frame(
                            "subscribed", {"granted": granted, "denied": denied}, frame_id=frame["frameId"]
                        )
                    )
                    if not scripted:
                        scripted = True
                        index = len(self.connections) - 1
                        if index < len(self.scripts):
                            script_task = asyncio.ensure_future(self.scripts[index](conn))
                elif frame["type"] == "ping" and self.respond_to_ping:
                    await ws.send(conn.frame("pong", {}, frame_id=frame["frameId"]))
                elif frame["type"] == "ack":
                    conn.acks.append((frame["channel"], frame["seq"]))
                    conn._ack_changed.set()
        except ConnectionClosed:
            pass
        finally:
            if script_task is not None and not script_task.done():
                script_task.cancel()
                with contextlib.suppress(asyncio.CancelledError, Exception):
                    await script_task
