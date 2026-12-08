"""The mock parts price API of the lift maintenance company, served on this computer only.

    uv run python -m liftlab.mockapi --profile flaky        # in a second terminal

It listens on 127.0.0.1 (port 8765 unless --port says otherwise) and answers
GET /v1/parts/<part>/price and GET /health. Every call needs the header
"Authorization: Bearer <key>", where the key is the course's demonstration key in .env.example.
That key opens nothing anywhere else.

Profiles, all deterministic, so that every participant meets the same failures:
  steady   every call answers after 50 ms
  flaky    some first attempts fail on purpose: 503 for every fourth part, a 2.5-second stall for
           every seventh, a dropped connection for every eleventh; P-SF-0080 is retired (404)
  limited  flaky, and at most 5 calls in any one second; more get 429 with Retry-After
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import threading
import time
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DEMO_KEY = "liftlab_demo_key_105_not_a_secret"
RETIRED = {"P-SF-0080"}
LIMIT_PER_SECOND = 5


def price_of(part: str) -> float:
    h = int(hashlib.sha256(part.encode()).hexdigest()[:8], 16)
    return round(40 + (h % 40000) / 100, 2)


def part_index(part: str) -> int:
    try:
        return int(part.rsplit("-", 1)[1])
    except (IndexError, ValueError):
        return 0


class State:
    def __init__(self, profile: str, latency: float):
        self.profile = profile
        self.latency = latency
        self.lock = threading.Lock()
        self.attempts: collections.Counter[str] = collections.Counter()
        self.window: collections.deque[float] = collections.deque()
        self.status: collections.Counter[int] = collections.Counter()
        self.key = os.environ.get("LIFTLAB_API_KEY", DEMO_KEY)


class Handler(BaseHTTPRequestHandler):
    server_version = "lift-parts-mock/1.0"
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):  # keep the terminal readable: one short line per call
        if not self.server.quiet:
            print(f"{self.command} {self.path} -> {args[1] if len(args) > 1 else ''}")

    def send(self, code: int, body: dict, headers: dict | None = None):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        for k, v in (headers or {}).items():
            self.send_header(k, str(v))
        self.end_headers()
        self.wfile.write(data)
        with self.server.state.lock:
            self.server.state.status[code] += 1

    def do_GET(self):
        st: State = self.server.state
        if self.path == "/health":
            return self.send(200, {"ok": True, "profile": st.profile})
        auth = self.headers.get("Authorization", "")
        if auth != f"Bearer {st.key}":
            return self.send(401, {"error": "unauthorised", "detail": "send Authorization: Bearer <key>"})
        parts = self.path.strip("/").split("/")
        if len(parts) != 4 or parts[:2] != ["v1", "parts"] or parts[3] != "price":
            return self.send(404, {"error": "not_found"})
        part = parts[2]
        if st.profile == "limited":
            with st.lock:
                t = time.monotonic()
                while st.window and t - st.window[0] > 1.0:
                    st.window.popleft()
                over = len(st.window) >= LIMIT_PER_SECOND
                if not over:
                    st.window.append(t)
            if over:
                return self.send(429, {"error": "rate_limited", "detail": f"{LIMIT_PER_SECOND} requests per second"},
                                 {"Retry-After": 1, "X-RateLimit-Limit": LIMIT_PER_SECOND, "X-RateLimit-Remaining": 0})
        with st.lock:
            st.attempts[part] += 1
            attempt = st.attempts[part]
        time.sleep(st.latency)
        if part in RETIRED:
            return self.send(404, {"error": "retired_part", "part": part})
        if st.profile in ("flaky", "limited") and attempt == 1:
            i = part_index(part)
            if i % 11 == 0:
                self.close_connection = True
                self.connection.close()  # the connection drops with no answer
                with st.lock:
                    st.status[0] += 1
                return
            if i % 7 == 0:
                time.sleep(2.5)  # a stall: a client without a timeout waits it out
            elif i % 4 == 0:
                return self.send(503, {"error": "unavailable", "detail": "try again"})
        return self.send(200, {"part": part, "price_sar": price_of(part), "in_stock": part_index(part) % 5 != 0},
                         {"Cache-Control": "max-age=300"})


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def handle_error(self, request, client_address):
        # a client that gave up (its timeout) or a connection the mock dropped on purpose is not
        # an error of the mock: keep the terminal quiet for those, report anything else
        import sys
        if isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):
            return
        super().handle_error(request, client_address)


def make_server(profile: str = "steady", port: int = 8765, latency: float = 0.05, quiet: bool = False) -> Server:
    srv = Server(("127.0.0.1", port), Handler)
    srv.state = State(profile, latency)
    srv.quiet = quiet
    return srv


@contextmanager
def serve(profile: str = "steady", port: int = 0, latency: float = 0.05):
    """Run the mock in a background thread (solutions and checks use this); yields the port."""
    srv = make_server(profile, port, latency, quiet=True)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        yield srv.server_address[1], srv.state
    finally:
        srv.shutdown()
        srv.server_close()


def main() -> None:
    ap = argparse.ArgumentParser(description="the mock parts price API")
    ap.add_argument("--profile", choices=["steady", "flaky", "limited"], default="steady")
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    srv = make_server(a.profile, a.port)
    print(f"mock parts API, profile {a.profile}, on http://127.0.0.1:{a.port} (Ctrl+C stops it)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
        print("stopped")


if __name__ == "__main__":
    main()
