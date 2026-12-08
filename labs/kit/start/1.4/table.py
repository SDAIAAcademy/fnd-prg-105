"""Turn runs.json into the measurement table: speed-up, efficiency and the cost of a night.

    uv run python table.py

Writes table.md (paste it into your notes) and results.json.
"""
from pathlib import Path

from liftlab.common import read_json, sar, vm_cost, write_json

ARCHIVE_NOTES = 2_400_000  # the nightly job tags the whole archive
SIZES = [("s1", 1), ("s2", 2), ("s4", 4), ("s8", 8)]


def speedup(serial_s: float, wall_s: float) -> float:
    """How many times faster than the serial run."""
    raise NotImplementedError("write speedup")


def efficiency(speed_up: float, workers: int) -> float:
    """The share of the ideal speed-up obtained: 1.0 means every worker did a full share."""
    raise NotImplementedError("write efficiency")


def size_for(workers: int) -> str:
    """The smallest machine of the price sheet with at least this many vCPUs."""
    return next(name for name, vcpu in SIZES if vcpu >= workers)


runs = read_json(Path("runs.json"))["runs"]
serial = next(r for r in runs if r["mode"] == "serial")
rows = []
for r in sorted(runs, key=lambda r: (r["mode"] != "serial", r["mode"], r["workers"])):
    su = speedup(serial["wall_s"], r["wall_s"])
    size = size_for(r["workers"])
    night_s = r["wall_s"] / r["notes"] * ARCHIVE_NOTES
    rows.append({"mode": r["mode"], "workers": r["workers"], "wall_s": r["wall_s"], "busy_cores": r["cpu_busy_cores"],
                 "peak_mib": r["rss_peak_mib"], "speed_up": round(su, 2), "efficiency": round(efficiency(su, r["workers"]), 2),
                 "machine": size, "night_minutes": round(night_s / 60, 1), "night_cost_sar": round(vm_cost(size, night_s), 4),
                 "same_answers": r["categories_digest"] == serial["categories_digest"]})
head = "| mode | workers | wall s | busy cores | peak MiB | speed-up | efficiency | machine | night min | night cost |"
md = [head, "|" + "---|" * 10]
for x in rows:
    md.append(f"| {x['mode']} | {x['workers']} | {x['wall_s']} | {x['busy_cores']} | {x['peak_mib']} | {x['speed_up']} | "
              f"{x['efficiency']} | {x['machine']} | {x['night_minutes']} | {sar(x['night_cost_sar'])} |")
Path("table.md").write_text("\n".join(md) + "\n", encoding="utf-8")
write_json(Path("results.json"), {"rows": rows})
print("\n".join(md))
