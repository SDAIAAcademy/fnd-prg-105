"""What a thousand runs of each small workload would cost on an s2, by the second.

    uv run python cost.py
"""
from pathlib import Path

from liftlab.common import prices, read_json, sar, write_json


def thousand_runs(wall_s: float, size: str = "s2") -> float:
    """1,000 runs of wall_s seconds each, at the machine's hourly rate, without the one-minute minimum."""
    return 1000 * wall_s / 3600 * prices()["vm"][size]["per_hour"]


wl = read_json(Path("workloads.json"))
res = {w: round(thousand_runs(wl[w]["wall_s"]), 4) for w in ("W1", "W2", "W3", "W4")}
for w, c in res.items():
    print(f"{w}: {sar(c)} for 1,000 runs on s2")
write_json(Path("results.json"), res)
