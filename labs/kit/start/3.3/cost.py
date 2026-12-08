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
    raise NotImplementedError("write monthly")


res = monthly(read_json(Path("refresh.json")))
print(f"{res['calls_per_night']:,.0f} calls a night: API {sar(res['api_sar'])}, machine {sar(res['machine_sar'])} "
      f"a month; {res['extra_call_share']:.0%} of the calls are retries")
write_json(Path("results.json"), res)
