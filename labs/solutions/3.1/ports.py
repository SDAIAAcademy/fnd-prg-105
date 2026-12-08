"""Knock on two ports of this computer: one where the mock API listens, one where nothing does.

    uv run python ports.py              (the mock must be running on 8765)
    uv run python ports.py --self-serve
"""
import argparse
import contextlib
import socket
import time

from liftlab.common import write_json
from liftlab.mockapi import serve


def try_port(host: str, port: int, timeout: float = 3.0) -> tuple[str, float]:
    """Open a TCP connection to host:port and close it. Return ("open", ms) when it connects,
    ("refused", ms) when the other side refuses (ConnectionRefusedError), ("no answer", ms) on a
    timeout. Measure ms with time.perf_counter()."""
    t = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            state = "open"
    except ConnectionRefusedError:
        state = "refused"
    except (TimeoutError, socket.timeout):
        state = "no answer"
    return state, (time.perf_counter() - t) * 1000


ap = argparse.ArgumentParser()
ap.add_argument("--port", type=int, default=8765)
ap.add_argument("--self-serve", action="store_true")
a = ap.parse_args()
ctx = serve("steady", 0) if a.self_serve else contextlib.nullcontext((a.port, None))
with ctx as (port, _):
    rows = []
    for p in (port, port + 1):
        state, ms = try_port("127.0.0.1", p)
        rows.append({"port": p, "state": state, "ms": round(ms, 2)})
        print(f"127.0.0.1:{p:<6} {state:<10} {ms:7.2f} ms")
write_json(__import__("pathlib").Path("ports.json"), {"rows": rows, "mock_port": port})
