"""Refresh the night's 80 part prices from the flaky mock with your client.

    uv run python refresh.py --self-serve

(or start the mock with --profile flaky in a second terminal and leave --self-serve out).
Writes refresh.json, one row per part; your client writes retry_log.jsonl.
"""
import argparse
import collections
import contextlib
import random
import time
from pathlib import Path

from liftlab.common import now, write_json
from liftlab.mockapi import serve
from liftlab.webcall import api_key


def night_list() -> list[str]:
    """The night's list: the first 16 parts of four families and the last 16 safety parts."""
    return [f"P-{fam}-{i:04d}" for fam in ("DR", "LV", "CT", "PW") for i in range(1, 17)] + \
           [f"P-SF-{i:04d}" for i in range(65, 81)]


def main() -> None:
    from client import AttemptLog, call_with_retries

    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--self-serve", action="store_true")
    ap.add_argument("--seed", type=int, default=105)
    a = ap.parse_args()
    if not api_key():
        raise SystemExit("no LIFTLAB_API_KEY: copy .env.example to .env in the workspace")
    log, rng = AttemptLog(), random.Random(a.seed)
    ctx = serve("flaky", 0) if a.self_serve else contextlib.nullcontext((a.port, None))
    with ctx as (port, _):
        t0 = time.perf_counter()
        rows = [call_with_retries(port, p, log, rng) for p in night_list()]
        wall = time.perf_counter() - t0
    calls = sum(r["attempts"] for r in rows)
    final = collections.Counter(str(r["status"]) for r in rows)
    write_json(Path("refresh.json"), {"at": now(), "parts": len(rows), "calls": calls, "wall_s": round(wall, 2),
                                      "final_status": dict(final), "rows": rows})
    print(f"{len(rows)} parts, {calls} calls, {wall:.1f} s; final status: {dict(final)}")


if __name__ == "__main__":
    main()
