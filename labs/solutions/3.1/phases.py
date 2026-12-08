"""Time the phases of one call to the mock parts API, twenty times, and keep the medians.

    uv run python phases.py              (the mock must be running on 8765, profile steady)
    uv run python phases.py --self-serve

The phases: name lookup (socket.getaddrinfo), connecting (sock.connect), sending the request
and waiting for the first byte of the answer, and reading the rest. A plain socket is used so
that every phase is visible; a library does the same steps out of sight.
"""
import argparse
import contextlib
import json
import socket
import statistics
import time
from pathlib import Path

from liftlab.common import now, write_json
from liftlab.mockapi import serve
from liftlab.webcall import api_key


def one_call(host: str, port: int, path: str) -> dict:
    """Return the milliseconds of each phase: lookup, connect, first_byte, rest, total, and the
    status code. Use time.perf_counter() before and after each step below."""
    t0 = time.perf_counter()
    family, kind, proto, _, address = socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM)[0]
    t1 = time.perf_counter()
    sock = socket.socket(family, kind, proto)
    sock.connect(address)
    t2 = time.perf_counter()
    request = (f"GET {path} HTTP/1.1\r\nHost: {host}\r\nAuthorization: Bearer {api_key()}\r\n"
               "Connection: close\r\n\r\n").encode()
    sock.sendall(request)
    first = sock.recv(1)
    t3 = time.perf_counter()
    rest = b""
    while chunk := sock.recv(65536):
        rest += chunk
    sock.close()
    t4 = time.perf_counter()
    status = int((first + rest).split(b" ", 2)[1])
    ms = lambda a, b: (b - a) * 1000
    return {"lookup": ms(t0, t1), "connect": ms(t1, t2), "first_byte": ms(t2, t3), "rest": ms(t3, t4),
            "total": ms(t0, t4), "status": status}


ap = argparse.ArgumentParser()
ap.add_argument("--port", type=int, default=8765)
ap.add_argument("--self-serve", action="store_true")
a = ap.parse_args()
ctx = serve("steady", 0) if a.self_serve else contextlib.nullcontext((a.port, None))
with ctx as (port, _):
    calls = [one_call("localhost", port, "/v1/parts/P-CT-0003/price") for _ in range(20)]
calls = [{k: round(v, 3) if isinstance(v, float) else v for k, v in c.items()} for c in calls]  # microseconds are enough
med = {k: round(statistics.median(c[k] for c in calls), 2) for k in ("lookup", "connect", "first_byte", "rest", "total")}
write_json(Path("phases.json"), {"at": now(), "calls": calls, "median_ms": med, "statuses": sorted({c["status"] for c in calls})})
print(json.dumps(med, indent=2))
