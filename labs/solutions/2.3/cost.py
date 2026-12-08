"""A night of price refreshes: 6,000 calls on an s1 machine, plus the API's own price per call.

    uv run python cost.py
"""
from pathlib import Path

from liftlab.common import prices, read_json, sar, vm_cost, write_json

CALLS_PER_NIGHT, NIGHTS = 6000, 30


def monthly(seconds_for_200: float) -> dict:
    """Scale the 200-call time to a night, price the night on s1 with vm_cost, add the API's
    parts_api_per_1000_calls for the night's calls, and give both parts for 30 nights."""
    night_s = seconds_for_200 / 200 * CALLS_PER_NIGHT
    machine = vm_cost("s1", night_s) * NIGHTS
    api = CALLS_PER_NIGHT / 1000 * prices()["parts_api_per_1000_calls"] * NIGHTS
    return {"night_seconds": round(night_s, 1), "machine_sar": round(machine, 4), "api_sar": round(api, 4)}


runs = read_json(Path("runs.json"))["runs"]
res = {k: monthly(v["wall_s"]) for k, v in runs.items()}
for k, v in res.items():
    print(f"{k:<10} machine {sar(v['machine_sar'])}  API calls {sar(v['api_sar'])}  per month")
write_json(Path("results.json"), res)
