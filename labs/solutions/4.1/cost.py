"""What the image and the run cost, from the tenancy's records.

    uv run python cost.py
"""
import json
from pathlib import Path

from liftlab.cloud import state
from liftlab.common import prices, read_json, sar, write_json


def month_in_registry(mib: float) -> float:
    """One month of an image of this many MiB in the registry, at registry_per_gib_month."""
    return mib / 1024 * prices()["registry_per_gib_month"]


def run_cost(size: str, seconds: float) -> float:
    """A run of this many seconds on a machine of this size: by the second, with the price
    sheet's minimum, at the size's hourly rate in Region A."""
    p = prices()
    return max(seconds, p["vm_minimum_seconds"]) / 3600 * p["vm"][size]["per_hour"] * p["region_factor"]["A"]


images = [r for r in state()["resources"].values() if r["kind"] == "image"]
log = [json.loads(x) for x in Path("run_log.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
start = next(e for e in log if e["event"] == "run_start")
end = next(e for e in log if e["event"] == "run_end")
res = {
    "images": [{"ref": r["name"], "mib": r["mib"], "month_sar": round(month_in_registry(r["mib"]), 6)} for r in images],
    "run_size": start["size"],
    "run_seconds": end["seconds"],
    "run_sar": round(run_cost(start["size"], end["seconds"]), 6),
    "tenancy_total_sar": read_json(Path("teardown.json"))["total_cost_sar"],
}
for i in res["images"]:
    print(f"{i['ref']:<24} {i['mib']:8.2f} MiB  {sar(i['month_sar'])} a month in the registry")
print(f"run {res['run_seconds']:.1f} s on {res['run_size']}: {sar(res['run_sar'])}; the tenancy's meter for the whole lab: {sar(res['tenancy_total_sar'])}")
write_json(Path("results.json"), res)
