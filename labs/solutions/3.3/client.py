"""A client for the parts price API that survives a bad night: a timeout on every call, retries
for the failures a later attempt can fix, and a back-off with jitter between attempts.

The reference solution of lab 3.3.
"""
from __future__ import annotations

import http.client
import json
import random
import time
from pathlib import Path

from liftlab.common import now
from liftlab.webcall import api_key

TIMEOUT_S = 1.0   # the longest one call may take before the client gives up on it
ATTEMPTS = 4      # the first call and at most three retries
BASE_S = 0.2      # the back-off after the first attempt is at most BASE_S, then it doubles
CAP_S = 2.0       # and it is never more than CAP_S


def get_price(port: int, part: str, timeout: float = TIMEOUT_S) -> tuple[int, dict, dict]:
    """One call: (status, headers, body). It raises TimeoutError when no answer comes within
    `timeout`, and ConnectionError when the connection drops."""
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
    """One JSON line per attempt in retry_log.jsonl. It never holds the key."""

    def __init__(self, path: Path = Path("retry_log.jsonl")):
        self.path = path
        path.write_text("", encoding="utf-8")

    def write(self, **fields) -> None:
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"at": now(), **fields}) + "\n")


def should_retry(outcome: str) -> bool:
    """outcome is a status as text ("200", "503", "404", ...) or "timeout" or "dropped".
    True when a later attempt may get a different answer; False when it would get the same one."""
    if outcome in ("timeout", "dropped"):
        return True  # the server may answer next time
    status = int(outcome)
    return status >= 500  # 2xx is done; 401, 403 and 404 would get the same answer again


def backoff_s(attempt: int, rng: random.Random) -> float:
    """The wait after failed attempt number `attempt` (1, 2, 3): full jitter, a random time
    between 0 and min(CAP_S, BASE_S * 2 ** (attempt - 1)), drawn with rng."""
    return rng.uniform(0, min(CAP_S, BASE_S * 2 ** (attempt - 1)))


def call_with_retries(port: int, part: str, log: AttemptLog, rng: random.Random) -> dict:
    """Up to ATTEMPTS attempts with get_price. For each attempt: catch TimeoutError (outcome
    "timeout") and ConnectionError ("dropped"), decide with should_retry, write one log line
    (part, attempt, outcome, ms, wait_s) and sleep backoff_s before the next attempt.
    Return {"part", "status" (the last status, None if there was none), "attempts", "elapsed_s"}
    and the fields of the last answer's body."""
    t0 = time.perf_counter()
    status, body = None, {}
    for attempt in range(1, ATTEMPTS + 1):
        t = time.perf_counter()
        try:
            status, _, body = get_price(port, part)
            outcome = str(status)
        except TimeoutError:
            status, body, outcome = None, {}, "timeout"
        except ConnectionError:
            status, body, outcome = None, {}, "dropped"
        again = should_retry(outcome) and attempt < ATTEMPTS
        wait = backoff_s(attempt, rng) if again else 0.0
        log.write(part=part, attempt=attempt, outcome=outcome,
                  ms=round((time.perf_counter() - t) * 1000, 1), wait_s=round(wait, 3))
        if not again:
            break
        time.sleep(wait)
    return {"part": part, "status": status, "attempts": attempt,
            "elapsed_s": round(time.perf_counter() - t0, 3), **body}
