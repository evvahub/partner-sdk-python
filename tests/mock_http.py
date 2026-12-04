"""A real local HTTP server for tests (stdlib only): the SDK talks to it over TCP like it would to the API.

Routes map ``(METHOD, path)`` to a queue of responses (the last one repeats) or to a callable. Every
request is recorded with its headers and body so tests can assert exactly what went on the wire.
"""

from __future__ import annotations

import json
import threading
from collections.abc import Callable
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlsplit


@dataclass
class Recorded:
    method: str
    path: str
    query: dict[str, str]
    headers: dict[str, str]
    body: bytes

    @property
    def json(self) -> Any:
        return json.loads(self.body) if self.body else None

    @property
    def form(self) -> dict[str, str]:
        return {k: v[0] for k, v in parse_qs(self.body.decode()).items()}

    def header(self, name: str) -> str | None:
        return self.headers.get(name.lower())


@dataclass
class Resp:
    status: int = 200
    json: Any = None
    headers: dict[str, str] = field(default_factory=dict)
    body: bytes | None = None
    delay: float = 0.0


Responder = Callable[[Recorded], Resp]


class _QuietServer(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request: Any, client_address: Any) -> None:
        # A client that aborts mid-request (the upload tests do it on purpose) is not a server failure.
        return


class MockServer:
    def __init__(self) -> None:
        self.requests: list[Recorded] = []
        self._routes: dict[tuple[str, str], list[Resp] | Responder] = {}
        self._lock = threading.Lock()
        handler = self._make_handler()
        self._httpd = _QuietServer(("127.0.0.1", 0), handler)
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)

    @property
    def url(self) -> str:
        host, port = self._httpd.server_address[:2]
        return f"http://{host!s}:{port}"

    def start(self) -> MockServer:
        self._thread.start()
        return self

    def stop(self) -> None:
        self._httpd.shutdown()
        self._httpd.server_close()

    def on(self, method: str, path: str, *responses: Resp | Responder) -> None:
        with self._lock:
            if len(responses) == 1 and callable(responses[0]) and not isinstance(responses[0], Resp):
                self._routes[(method.upper(), path)] = responses[0]
            else:
                self._routes[(method.upper(), path)] = [r for r in responses if isinstance(r, Resp)]

    def calls(self, method: str, path: str) -> list[Recorded]:
        with self._lock:
            return [r for r in self.requests if r.method == method.upper() and r.path == path]

    def _respond(self, recorded: Recorded) -> Resp:
        with self._lock:
            self.requests.append(recorded)
            route = self._routes.get((recorded.method, recorded.path))
            if route is None:
                return Resp(
                    404, {"code": "NOT_FOUND", "error": f"no mock for {recorded.method} {recorded.path}"}
                )
            if callable(route):
                responder = route
            else:
                response = route.pop(0) if len(route) > 1 else route[0]
                return response
        return responder(recorded)

    def _make_handler(self) -> type[BaseHTTPRequestHandler]:
        server = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, format: str, *args: Any) -> None:
                return

            def _read_body(self) -> bytes:
                if self.headers.get("Transfer-Encoding", "").lower() == "chunked":
                    chunks = []
                    while True:
                        size = int(self.rfile.readline().strip(), 16)
                        if size == 0:
                            self.rfile.readline()
                            break
                        chunks.append(self.rfile.read(size))
                        self.rfile.readline()
                    return b"".join(chunks)
                length = int(self.headers.get("Content-Length") or 0)
                return self.rfile.read(length) if length else b""

            def _handle(self) -> None:
                parts = urlsplit(self.path)
                recorded = Recorded(
                    method=self.command,
                    path=parts.path,
                    query={k: v[0] for k, v in parse_qs(parts.query, keep_blank_values=True).items()},
                    headers={k.lower(): v for k, v in self.headers.items()},
                    body=self._read_body(),
                )
                response = server._respond(recorded)
                if response.delay:
                    threading.Event().wait(response.delay)
                if response.body is not None:
                    payload = response.body
                    content_type = response.headers.get("Content-Type", "application/octet-stream")
                elif response.json is not None:
                    payload = json.dumps(response.json).encode()
                    content_type = "application/json"
                else:
                    payload = b""
                    content_type = "application/json"
                self.send_response(response.status)
                headers = {"Content-Type": content_type, **response.headers}
                for key, value in headers.items():
                    self.send_header(key, value)
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                if payload and self.command != "HEAD":
                    self.wfile.write(payload)

            do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do_HEAD = _handle

        return Handler
