"""What the loader's conversion costs for model X (3 billion parameters, stored at fp16).

    uv run python cost.py

The machine must hold the weights as the loader leaves them in memory, with the overhead and
runtime allowance of lab 2.1. The model runs 2 hours a night for 30 nights.
"""
from pathlib import Path

from liftlab.common import prices, sar, write_json

OVERHEAD, RUNTIME_GIB, HOURS = 1.2, 1.0, 2 * 30
X_PARAMS = 3.0e9


def monthly(gib_needed: float) -> tuple[str, float]:
    """The cheapest processor machine (not g1) that holds gib_needed, and its cost for HOURS hours."""
    vms = {k: v for k, v in prices()["vm"].items() if "accelerators" not in v}
    fits = [k for k, v in vms.items() if v["memory_gib"] >= gib_needed]
    vm = min(fits, key=lambda k: vms[k]["per_hour"])
    return vm, vms[vm]["per_hour"] * HOURS


res = {}
for label, bytes_per in (("converted to fp32 on load", 4), ("kept as stored, fp16", 2)):
    need = X_PARAMS * bytes_per / 2**30 * OVERHEAD + RUNTIME_GIB
    vm, month = monthly(need)
    res[label] = {"needs_gib": round(need, 2), "machine": vm, "monthly_sar": round(month, 2)}
    print(f"{label:<27} needs {need:5.2f} GiB -> {vm}  {sar(month)} per month")
write_json(Path("results.json"), res)
