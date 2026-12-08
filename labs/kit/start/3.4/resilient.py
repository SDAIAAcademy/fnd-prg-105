"""A finished resilient client, so that this lab does not depend on your lab 3.3: a timeout on
every call, retries of 5xx, 429, timeouts and dropped connections, and full-jitter back-off.

Two hooks are new. `pace` is called before every attempt (your Pacer's wait). `retry_after`
reads a 429 or 503 answer's headers and returns the seconds the server asked for, or None; when
it returns a number, the client waits that long instead of its own back-off.
You do not need to change this file.
"""
from __future__ import annotations

import http.client
import json
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable

from liftlab.common import now
from liftlab.webcall import api_key

TIMEOUT_S, ATTEMPTS, BASE_S, CAP_S = 1.0, 4, 0.2, 2.0


def get_price(port: int, part: str, timeout: float = TIMEOUT_S) -> tuple[int, dict, dict]:
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        conn.request("GET", f"/v1/parts/{part}/price",
                     headers={"Authorization": f"Bearer {api_key()}", "Accept": "application/json"})
        r = conn.getresponse()
        body = r.read()
        return r.status, dict(r.getheaders()), json.loads(body or b"{}")
    finally:
        conn.close()


class AttemptLog:
    """One JSON line per attempt; safe to share between threads. It never holds the key."""

    def __init__(self, path: Path):
        self.path, self.lock = path, threading.Lock()
        path.write_text("", encoding="utf-8")

    def write(self, **fields) -> None:
        line = json.dumps({"at": now(), **fields}) + "\n"
        with self.lock, self.path.open("a", encoding="utf-8") as f:
            f.write(line)


def should_retry(outcome: str) -> bool:
    if outcome in ("timeout", "dropped"):
        return True
    status = int(outcome)
    return status == 429 or status >= 500


def call_with_retries(port: int, part: str, log: AttemptLog, rng: random.Random,
                      pace: Callable[[], None] | None = None,
                      retry_after: Callable[[dict], float | None] | None = None) -> dict:
    t0 = time.perf_counter()
    status, body = None, {}
    for attempt in range(1, ATTEMPTS + 1):
        if pace:
            pace()
        t = time.perf_counter()
        headers: dict = {}
        try:
            status, headers, body = get_price(port, part)
            outcome = str(status)
        except TimeoutError:
            status, body, outcome = None, {}, "timeout"
        except ConnectionError:
            status, body, outcome = None, {}, "dropped"
        again = should_retry(outcome) and attempt < ATTEMPTS
        asked = retry_after(headers) if (retry_after and again and status in (429, 503)) else None
        wait = asked if asked is not None else (rng.uniform(0, min(CAP_S, BASE_S * 2 ** (attempt - 1))) if again else 0.0)
        log.write(part=part, attempt=attempt, outcome=outcome, ms=round((time.perf_counter() - t) * 1000, 1),
                  wait_s=round(wait, 3), asked_s=asked, header=headers.get("Retry-After"))
        if not again:
            break
        time.sleep(wait)
    return {"part": part, "status": status, "attempts": attempt,
            "elapsed_s": round(time.perf_counter() - t0, 3), **body}


def run_night(port: int, parts: list[str], workers: int, log: AttemptLog, seed: int = 105,
              pace: Callable[[], None] | None = None,
              retry_after: Callable[[dict], float | None] | None = None) -> tuple[list[dict], float]:
    """Price every part with `workers` threads; each thread has its own random generator."""
    local = threading.local()

    def one(p: str) -> dict:
        if not hasattr(local, "rng"):
            local.rng = random.Random(f"{seed}-{threading.get_ident()}")
        return call_with_retries(port, p, log, local.rng, pace, retry_after)

    t0 = time.perf_counter()
    with ThreadPoolExecutor(workers) as ex:
        rows = list(ex.map(one, parts))
    return rows, time.perf_counter() - t0


def summary(rows: list[dict], wall: float, log_path: Path) -> dict:
    entries = [json.loads(x) for x in log_path.read_text(encoding="utf-8").splitlines() if x.strip()]
    calls = len(entries)
    limited = sum(e["outcome"] == "429" for e in entries)
    return {"at": now(), "parts": len(rows), "calls": calls, "calls_429": limited,
            "share_429": round(limited / calls, 4) if calls else 0.0, "wall_s": round(wall, 2),
            "priced": sum(r["status"] == 200 for r in rows),
            "not_priced": [r["part"] for r in rows if r["status"] != 200]}
