"""A thousand calls to the parts API: the API's price, plus the machine's time spent waiting.

    uv run python cost.py
"""
from pathlib import Path

from liftlab.common import prices, read_json, sar, write_json


def thousand_calls(total_ms: float) -> dict:
    """The API's parts_api_per_1000_calls, and 1,000 calls one after another of total_ms each on
    an s1, by the second (no one-minute minimum)."""
    p = prices()
    return {"api_sar": round(p["parts_api_per_1000_calls"], 4),
            "machine_sar": round(1000 * total_ms / 1000 / 3600 * p["vm"]["s1"]["per_hour"], 6)}


med = read_json(Path("phases.json"))["median_ms"]
res = thousand_calls(med["total"])
print(f"API {sar(res['api_sar'])} + machine {sar(res['machine_sar'])} for 1,000 calls of {med['total']} ms")
write_json(Path("results.json"), res)
