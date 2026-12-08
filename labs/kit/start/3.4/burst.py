"""The night's refresh as a hurried team member made it faster: 8 threads, no pacing, and the
server's Retry-After ignored. The mock runs with profile limited: at most 5 calls a second.

    uv run python burst.py --self-serve

(or start the mock with --profile limited in a second terminal and leave --self-serve out).
Writes burst.json and burst_log.jsonl.
"""
import argparse
import contextlib
from pathlib import Path

from liftlab.common import data_dir, pick, read_json, write_json
from liftlab.mockapi import serve
from liftlab.webcall import api_key
from resilient import AttemptLog, run_night, summary

WORKERS = 8


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--self-serve", action="store_true")
    a = ap.parse_args()
    if not api_key():
        raise SystemExit("no LIFTLAB_API_KEY: copy .env.example to .env in the workspace")
    parts = read_json(data_dir() / "parts.json")[:pick(300, 60)]
    log = AttemptLog(Path("burst_log.jsonl"))
    ctx = serve("limited", 0) if a.self_serve else contextlib.nullcontext((a.port, None))
    with ctx as (port, _):
        rows, wall = run_night(port, parts, WORKERS, log)
    res = {"workers": WORKERS, **summary(rows, wall, log.path)}
    write_json(Path("burst.json"), res)
    print(f"burst: {res['parts']} parts, {res['calls']} calls, {res['share_429']:.0%} refused with 429, "
          f"{res['priced']} priced, {wall:.1f} s")


if __name__ == "__main__":
    main()
