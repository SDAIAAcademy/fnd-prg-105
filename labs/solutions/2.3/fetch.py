"""Fetch the prices of 200 parts from the mock parts API, one after another or with asyncio.

    uv run python fetch.py --mode seq
    uv run python fetch.py --mode async --limit 20

Start the API first in a second terminal: uv run python -m liftlab.mockapi --profile steady
(--self-serve starts it inside this process instead, as the solution run does.)
"""
import argparse
import asyncio
import contextlib
import json
from pathlib import Path

from liftlab.common import data_dir, now, read_json, write_json
from liftlab.mockapi import serve
from liftlab.monitor import Monitor
from liftlab.webcall import aget_json, api_key, get_json


def fetch_all_seq(parts: list[str], port: int) -> list[dict]:
    out = []
    for p in parts:
        status, _, body = get_json(port, f"/v1/parts/{p}/price", timeout=5)
        out.append({"part": p, "status": status, **body})
    return out


async def fetch_all_async(parts: list[str], port: int, limit: int) -> list[dict]:
    """Start one task per part with aget_json, but let at most `limit` calls be in flight at once
    (asyncio.Semaphore), and return the results in the order of `parts` (asyncio.gather)."""
    gate = asyncio.Semaphore(limit)

    async def one(p: str) -> dict:
        async with gate:
            status, body = await aget_json(port, f"/v1/parts/{p}/price")
        return {"part": p, "status": status, **body}

    return await asyncio.gather(*(one(p) for p in parts))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["seq", "async"], required=True)
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--self-serve", action="store_true")
    a = ap.parse_args()
    if not api_key():
        raise SystemExit("no LIFTLAB_API_KEY: copy .env.example to .env in the workspace")
    parts = read_json(data_dir() / "parts.json")[:200]
    ctx = serve("steady", 0) if a.self_serve else contextlib.nullcontext((a.port, None))
    with ctx as (port, _):
        with Monitor() as m:
            rows = fetch_all_seq(parts, port) if a.mode == "seq" else asyncio.run(fetch_all_async(parts, port, a.limit))
    ok = sum(r["status"] == 200 for r in rows)
    key = a.mode if a.mode == "seq" else f"async-{a.limit}"
    res = read_json(Path("runs.json")) if Path("runs.json").exists() else {"runs": {}}
    res["runs"][key] = {"at": now(), "calls": len(rows), "ok": ok, **m.summary}
    write_json(Path("runs.json"), res)
    print(f"{key:<10}{len(rows)} calls, {ok} ok, {m.summary['wall_s']:.2f} s, busy cores {m.summary['cpu_busy_cores']}")


if __name__ == "__main__":
    main()
