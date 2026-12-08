"""Two small HTTP helpers on the standard library, for the mock parts API.

get_json   a blocking call (http.client), with a timeout
aget_json  the same call for asyncio: while it waits for the answer, the event loop runs others
"""
from __future__ import annotations

import asyncio
import http.client
import json
import os

from .common import load_env
from .mockapi import DEMO_KEY


def api_key() -> str:
    """The key comes from the environment, never from the code: LIFTLAB_API_KEY, which the
    workspace's .env.example sets to the course's demonstration key."""
    load_env()
    return os.environ.get("LIFTLAB_API_KEY", "")


def get_json(port: int, path: str, key: str | None = None, timeout: float | None = None) -> tuple[int, dict, dict]:
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        conn.request("GET", path, headers={"Authorization": f"Bearer {key if key is not None else api_key()}",
                                           "Accept": "application/json"})
        r = conn.getresponse()
        body = r.read()
        return r.status, dict(r.getheaders()), json.loads(body or b"{}")
    finally:
        conn.close()


async def aget_json(port: int, path: str, key: str | None = None) -> tuple[int, dict]:
    reader, writer = await asyncio.open_connection("127.0.0.1", port)
    k = key if key is not None else api_key()
    writer.write((f"GET {path} HTTP/1.1\r\nHost: 127.0.0.1\r\nAuthorization: Bearer {k}\r\n"
                  "Accept: application/json\r\nConnection: close\r\n\r\n").encode())
    await writer.drain()
    raw = await reader.read()
    writer.close()
    await writer.wait_closed()
    head, _, body = raw.partition(b"\r\n\r\n")
    status = int(head.split(b" ", 2)[1])
    return status, json.loads(body or b"{}")


__all__ = ["DEMO_KEY", "api_key", "get_json", "aget_json"]
