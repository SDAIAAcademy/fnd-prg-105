"""The night, end to end, under the budget guard: time a sample here, estimate the night's cost,
ask the guard, then create the machine, run the image, delete the machine, and write night.json.

    uv run python run_night.py              the tenancy's own cap
    uv run python run_night.py --cap 3.2    pretend the cap is lower (the stretch)
"""
import argparse
import json
import time
from pathlib import Path

from guard import allowed
from liftlab import cloud
from liftlab.common import data_dir, prices, read_json, sar, write_json
from liftlab.jobs import load_notes, tag_note

ap = argparse.ArgumentParser()
ap.add_argument("--cap", type=float, default=None)
ap.add_argument("--size", default="s2")
a = ap.parse_args()

notes = load_notes(data_dir() / "notes.jsonl")
sample = notes[:500]
t0 = time.perf_counter()
for n in sample:
    tag_note(n)
per_note = (time.perf_counter() - t0) / len(sample)
p = prices()
est_s = per_note * len(notes) * 1.5 + 5  # x1.5 for reading and writing the parts, +5 s to start
est_sar = max(est_s, p["vm_minimum_seconds"]) / 3600 * p["vm"][a.size]["per_hour"]
cap = a.cap if a.cap is not None else cloud.cap()
spent = cloud.meter_total()
ok = allowed(est_sar, spent, cap)
night = {"notes": len(notes), "sample_per_note_ms": round(per_note * 1000, 4), "estimate_s": round(est_s, 1),
         "estimate_sar": round(est_sar, 6), "spent_before_sar": round(spent, 6), "cap_sar": cap,
         "decision": "run" if ok else "refused by the guard"}
print(f"estimate {est_s:.0f} s, {sar(est_sar)}; spent so far {sar(spent)} of a cap of {sar(cap)}: {night['decision']}", flush=True)
if ok:
    log = Path("run_log.jsonl")
    cloud.main(["vm", "create", "night-vm", "--size", a.size, "--region", "A", "--role", "tagger-role"])
    code = cloud.main(["vm", "run", "night-vm", "--image", "tagger:1", "--log", str(log), "--", "python", "tag_job.py"])
    cloud.main(["vm", "delete", "night-vm"])
    end = [e for e in map(json.loads, log.read_text(encoding="utf-8").splitlines()) if e["event"] == "run_end"][-1]
    vm = cloud.state()["resources"]["night-vm"]
    night.update({"exit_code": code, "actual_run_s": end["seconds"], "machine_sar": cloud.cost_of(vm)})
write_json(Path("night.json"), night)
raise SystemExit(0 if ok and night.get("exit_code") == 0 else 2)
