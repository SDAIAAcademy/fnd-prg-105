"""What the retries cost when the real night refreshes 12,000 parts.

    uv run python cost.py
"""
from pathlib import Path

from liftlab.common import prices, read_json, sar, write_json

PARTS_PER_NIGHT = 12_000
NIGHTS = 30


def monthly(refresh: dict) -> dict:
    """Scale refresh.json to PARTS_PER_NIGHT parts for NIGHTS nights. Return calls_per_night
    (calls per part times the parts), api_sar (at parts_api_per_1000_calls), machine_sar (the
    run's seconds per part times the parts, on an s1, by the second) and extra_call_share (the
    calls beyond one per part, as a share of all calls)."""
    p = prices()
    per_part_calls = refresh["calls"] / refresh["parts"]
    per_part_s = refresh["wall_s"] / refresh["parts"]
    calls = per_part_calls * PARTS_PER_NIGHT
    return {"calls_per_night": round(calls),
            "api_sar": round(NIGHTS * calls / 1000 * p["parts_api_per_1000_calls"], 4),
            "machine_sar": round(NIGHTS * per_part_s * PARTS_PER_NIGHT / 3600 * p["vm"]["s1"]["per_hour"], 4),
            "extra_call_share": round(1 - refresh["parts"] / refresh["calls"], 4)}


res = monthly(read_json(Path("refresh.json")))
print(f"{res['calls_per_night']:,.0f} calls a night: API {sar(res['api_sar'])}, machine {sar(res['machine_sar'])} "
      f"a month; {res['extra_call_share']:.0%} of the calls are retries")
write_json(Path("results.json"), res)
