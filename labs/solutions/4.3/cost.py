"""What the two runs of the job cost, and what the machine cost while it waited between them.

    uv run python cost.py
"""
import json
from pathlib import Path

from liftlab.common import prices, read_json, sar, write_json


def run_cost(size: str, seconds: float) -> float:
    """A run of this many seconds on a machine of this size in Region A: by the second, with
    the price sheet's minimum."""
    p = prices()
    return max(seconds, p["vm_minimum_seconds"]) / 3600 * p["vm"][size]["per_hour"] * p["region_factor"]["A"]


log = [json.loads(x) for x in Path("run_log.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
starts = [e for e in log if e["event"] == "run_start"]
ends = [e for e in log if e["event"] == "run_end"]
runs = [{"exit_code": e["exit_code"], "seconds": e["seconds"], "sar": round(run_cost(s["size"], e["seconds"]), 6)}
        for s, e in zip(starts, ends)]
vm = next(d for d in read_json(Path("teardown.json"))["deleted"] if d["kind"] == "vm")
res = {"runs": runs, "runs_sar": round(sum(r["sar"] for r in runs), 6), "machine_lifetime_sar": vm["cost_sar"],
       "denials": sum(1 for e in log if e.get("event") == "access" and e["decision"] == "deny")}
for r in runs:
    print(f"run: exit {r['exit_code']}, {r['seconds']:.1f} s, {sar(r['sar'])}")
print(f"the machine from creation to deletion: {sar(res['machine_lifetime_sar'])}; denials in the log: {res['denials']}")
write_json(Path("results.json"), res)
