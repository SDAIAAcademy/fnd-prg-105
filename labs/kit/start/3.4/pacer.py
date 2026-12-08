"""Two pieces that keep a client inside the owner's limit. Write both.

Pacer          a token bucket shared by every thread: wait() returns when the caller may send
retry_after_s  the seconds a 429 or 503 answer asks the client to wait, from its Retry-After header
"""
from __future__ import annotations

import threading
import time
from email.utils import parsedate_to_datetime


class Pacer:
    """At most `rate` calls a second over time, and never more than `capacity` at once.

    Keep `tokens` (start at capacity) and the time you last added tokens. In wait(): under the
    lock, add (now - last) * rate tokens, never more than capacity; if a whole token is there,
    take it and return; if not, work out how long until there is one, release the lock, sleep
    that long and try again. Use time.monotonic(), never the wall clock."""

    def __init__(self, rate: float, capacity: float = 1.0):
        self.rate = rate
        self.capacity = capacity
        self.lock = threading.Lock()
        raise NotImplementedError("finish Pacer.__init__ and write wait")

    def wait(self) -> None:
        raise NotImplementedError("write Pacer.wait")


def retry_after_s(headers: dict) -> float | None:
    """Retry-After holds either a number of seconds ("1") or an HTTP date
    ("Wed, 25 Nov 2026 02:00:05 GMT"). Return the seconds to wait (0 or more), or None when the
    header is missing or unreadable. parsedate_to_datetime reads the date form."""
    raise NotImplementedError("write retry_after_s")
