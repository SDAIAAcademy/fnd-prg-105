"""The same night, inside the limit: 4 threads share one Pacer, and a 429 waits as long as the
server asks. It must finish before the deadline with almost no 429 answers.

    uv run python paced.py --self-serve

(or start the mock with --profile limited in a second terminal and leave --self-serve out).
Writes paced.json and paced_log.jsonl. With --no-pace it runs with Retry-After honoured but no
Pacer (write retry_after_s first, then try it), and writes no_pace.json and no_pace_log.jsonl.
"""
import argparse
import contextlib
from pathlib import Path

from liftlab.common import data_dir, pick, read_json, write_json
from liftlab.mockapi import serve
from liftlab.webcall import api_key
from pacer import Pacer, retry_after_s
from resilient import AttemptLog, run_night, summary

WORKERS = 4
RATE = 4.5           # calls a second: under the owner's 5, with room for the clocks to differ
DEADLINE_S = pick(120, 30)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--self-serve", action="store_true")
    ap.add_argument("--no-pace", action="store_true")
    a = ap.parse_args()
    if not api_key():
        raise SystemExit("no LIFTLAB_API_KEY: copy .env.example to .env in the workspace")
    parts = read_json(data_dir() / "parts.json")[:pick(300, 60)]
    name = "no_pace" if a.no_pace else "paced"
    log = AttemptLog(Path(f"{name}_log.jsonl"))
    pace = None if a.no_pace else Pacer(RATE).wait
    ctx = serve("limited", 0) if a.self_serve else contextlib.nullcontext((a.port, None))
    with ctx as (port, _):
        rows, wall = run_night(port, parts, WORKERS, log, pace=pace, retry_after=retry_after_s)
    res = {"workers": WORKERS, "rate": None if a.no_pace else RATE, "deadline_s": DEADLINE_S,
           **summary(rows, wall, log.path)}
    write_json(Path(f"{name}.json"), res)
    print(f"{name}: {res['parts']} parts, {res['calls']} calls, {res['share_429']:.1%} refused with 429, "
          f"{res['priced']} priced, {wall:.1f} s (deadline {DEADLINE_S} s)")


if __name__ == "__main__":
    main()
