"""What the burst and the paced night cost a month at 12,000 parts a night, wasted calls included.

    uv run python cost.py
"""
from pathlib import Path

from liftlab.common import prices, read_json, sar, write_json

PARTS_PER_NIGHT = 12_000
NIGHTS = 30


def monthly(run: dict) -> dict:
    """Scale a run (burst.json or paced.json) to PARTS_PER_NIGHT parts for NIGHTS nights.
    Return api_sar (every call at parts_api_per_1000_calls: the training price sheet bills a 429
    too), wasted_sar (the part of api_sar spent on 429 answers) and unpriced_parts (the parts
    left without a price, scaled the same way)."""
    p = prices()["parts_api_per_1000_calls"]
    scale = PARTS_PER_NIGHT / run["parts"]
    return {"api_sar": round(NIGHTS * run["calls"] * scale / 1000 * p, 4),
            "wasted_sar": round(NIGHTS * run["calls_429"] * scale / 1000 * p, 4),
            "unpriced_parts": round(len(run["not_priced"]) * scale)}


res = {name: monthly(read_json(Path(f"{name}.json"))) for name in ("burst", "paced")}
for name, r in res.items():
    print(f"{name:<6}API {sar(r['api_sar'])} a month, of which wasted on 429 {sar(r['wasted_sar'])}; "
          f"{r['unpriced_parts']:,.0f} parts a night without a price")
write_json(Path("results.json"), res)
