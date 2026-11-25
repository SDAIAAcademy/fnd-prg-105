"""Find the cliff, compute bandwidth and price a million million reads.

    uv run python analyse.py
"""
import json
from pathlib import Path

from liftlab.common import prices, read_json, write_json


def cliff_size(rows: list[dict]) -> int:
    """The smallest size (KiB) at which a random read costs at least three times as much as
    at the smallest size."""
    base = rows[0]["random_ns"]
    for r in rows:
        if r["random_ns"] >= 3 * base:
            return r["size_kib"]
    return rows[-1]["size_kib"]


def bandwidth_gib_s(ns_per_element: float, bytes_per_element: int = 8) -> float:
    """Bytes per second, in GiB per second, when each element takes ns_per_element."""
    return bytes_per_element / (ns_per_element * 1e-9) / 2**30


def cost_per_trillion_reads(ns_per_element: float, size: str = "s2") -> float:
    """The marginal cost of a million million (10 to the 12th) reads on a machine of this size:
    the seconds they take times the price per second (no one-minute minimum here)."""
    per_second = prices()["vm"][size]["per_hour"] / 3600
    return round(ns_per_element * 1000 * per_second, 4)  # 1e12 reads x ns x 1e-9 s/ns


sweep = read_json(Path("sweep.json"))
rows = sweep["rows"]
big = rows[-1]
res = {
    "cliff_kib": cliff_size(rows),
    "largest_kib": big["size_kib"],
    "sequential_gib_s": round(bandwidth_gib_s(big["sequential_ns"]), 2),
    "random_gib_s": round(bandwidth_gib_s(big["random_ns"]), 2),
    "random_over_sequential": round(big["random_ns"] / big["sequential_ns"], 1),
    "cost_per_trillion_sequential_sar": cost_per_trillion_reads(big["sequential_ns"]),
    "cost_per_trillion_random_sar": cost_per_trillion_reads(big["random_ns"]),
}
write_json(Path("results.json"), res)
print(json.dumps(res, indent=2))
