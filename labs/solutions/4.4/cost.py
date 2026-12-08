"""The night against its estimate, the leftovers per month, and the tenancy's meter.

    uv run python cost.py
"""
from pathlib import Path

from liftlab.common import read_json, sar, write_json


def leftovers_month(leftovers: dict) -> float:
    """The sum of per_month_if_left_sar over the leftovers (skip keys that start with _)."""
    return sum(v["per_month_if_left_sar"] for k, v in leftovers.items() if not k.startswith("_"))


night = read_json(Path("night.json"))
td = read_json(Path("teardown.json"))
res = {"night_estimate_sar": night["estimate_sar"], "night_machine_sar": night.get("machine_sar"),
       "gap_sar": round(night.get("machine_sar", 0) - night["estimate_sar"], 6),
       "leftovers_month_sar": round(leftovers_month(read_json(Path("leftovers.json"))), 4),
       "meter_total_sar": td["total_cost_sar"]}
print(f"night: estimate {sar(res['night_estimate_sar'])}, machine {sar(res['night_machine_sar'] or 0)}; "
      f"leftovers {sar(res['leftovers_month_sar'])} a month if left; meter {sar(res['meter_total_sar'])}")
write_json(Path("results.json"), res)
