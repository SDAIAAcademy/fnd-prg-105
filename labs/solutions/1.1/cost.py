"""Turn the measured run into a cost: what the nightly job costs per month on a machine of size
s2, from the course's training price sheet.

    uv run python cost.py
"""
from pathlib import Path

from liftlab.common import read_json, sar, vm_cost, write_json

NOTES_PER_NIGHT = 2_400_000  # the whole archive is tagged again every night
NIGHTS_PER_MONTH = 30


def monthly_cost(wall_s: float, notes_measured: int) -> float:
    """Scale the measured time to one night's notes, price one night on an s2 machine with
    vm_cost (billed per second, one-minute minimum), and multiply by the nights of a month."""
    seconds_per_night = wall_s / notes_measured * NOTES_PER_NIGHT
    return vm_cost("s2", seconds_per_night) * NIGHTS_PER_MONTH


res = read_json(Path("results.json"))
for run in res["runs"]:
    run["monthly_cost_sar"] = round(monthly_cost(run["wall_s"], run["notes"]), 6)
    print(f"{run['label']:<8} {run['wall_s']:>7.2f} s for {run['notes']:,} notes -> {sar(run['monthly_cost_sar'])} per month on s2")
write_json(Path("results.json"), res)
