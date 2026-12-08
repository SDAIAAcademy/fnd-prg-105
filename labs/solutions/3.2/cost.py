"""The cost of the refused call: one more call to the API, and the machine waiting while it waits.

    uv run python cost.py
"""
from pathlib import Path

from liftlab.common import prices, sar, write_json

WAIT_S = 2  # line 33 of the trace


def refused_call_cost(nights_per_month: int = 30, refusals_per_night: int = 400) -> dict:
    """Per month: the refused calls at parts_api_per_1000_calls (the training price sheet bills
    every answered call, refusals included), and WAIT_S seconds of an s1 per refusal, by the second."""
    p = prices()
    refusals = nights_per_month * refusals_per_night
    return {"refusals": refusals,
            "api_sar": round(refusals / 1000 * p["parts_api_per_1000_calls"], 4),
            "machine_sar": round(refusals * WAIT_S / 3600 * p["vm"]["s1"]["per_hour"], 4)}


res = refused_call_cost()
print(f"refused calls {sar(res['api_sar'])} + waiting {sar(res['machine_sar'])} per month")
write_json(Path("results.json"), res)
