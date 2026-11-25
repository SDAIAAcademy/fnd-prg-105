"""Run small versions of the four workload cards under the monitor and write workloads.json.

    uv run python workloads.py

W1 tags notes; W2 makes random lookups in a large table in memory; W3 reads many small files;
W4 loads model weights from disk. Each prints its monitor row and one measure of its own. Times
depend on this machine; the files of W3 and W4 were just written, so they come from the page
cache: a first load on a fresh cloud machine reads them from its disk.
"""
import json
import shutil
import time
from pathlib import Path

import numpy as np

from liftlab import jobs
from liftlab.common import data_dir, machine, now, pick, read_json, write_json
from liftlab.monitor import Monitor

out = {"at": now(), "machine": machine()}
cards = {c["id"]: c for c in read_json(data_dir() / "workloads.json")}

# W1 · tag notes, serially
notes = jobs.load_notes(data_dir() / "notes.jsonl", pick(20000, 6000))
with Monitor() as m:
    jobs.run_serial(notes)
out["W1"] = {**m.summary, "notes_per_s": round(len(notes) / m.summary["wall_s"])}

# W2 · random lookups in a table held in memory
n = pick(512, 128) * 2**20 // 8
table = np.random.default_rng(1).random(n)
k = pick(4_000_000, 1_000_000)
idx = np.random.default_rng(2).integers(0, n, k)
seq = np.arange(k)
with Monitor() as m:
    t = time.perf_counter(); float(table[idx].sum()); t_rand = time.perf_counter() - t
    t = time.perf_counter(); float(table[seq].sum()); t_seq = time.perf_counter() - t
out["W2"] = {**m.summary, "table_mib": round(n * 8 / 2**20), "ns_per_random_lookup": round(t_rand / k * 1e9, 2),
             "ns_per_in_order_lookup": round(t_seq / k * 1e9, 2)}
del table, idx, seq

# W3 · many small files
folder = Path("small")
if folder.exists():
    shutil.rmtree(folder)
folder.mkdir()
for note in notes[:3000]:
    (folder / f"{note['note_id']}.json").write_text(json.dumps(note), encoding="utf-8")
with Monitor() as m:
    count = 0
    for p in folder.iterdir():
        json.loads(p.read_text(encoding="utf-8"))
        count += 1
total = sum(p.stat().st_size for p in folder.iterdir())
out["W3"] = {**m.summary, "files": count, "files_per_s": round(count / m.summary["wall_s"]),
             "mib_per_s": round(total / 2**20 / m.summary["wall_s"], 2)}
shutil.rmtree(folder)

# W4 · load model weights
wpath = Path("weights.npy")
size_n = pick(33_497_600, 10_583_712)  # model M (full) or S (quick), fp32
np.save(wpath, np.random.default_rng(3).standard_normal(size_n, dtype=np.float32))
with Monitor() as m:
    w = np.load(wpath)
out["W4"] = {**m.summary, "file_mib": round(wpath.stat().st_size / 2**20, 1),
             "mib_per_s": round(wpath.stat().st_size / 2**20 / m.summary["wall_s"], 1)}
del w
wpath.unlink()

write_json(Path("workloads.json"), out)
for w in ("W1", "W2", "W3", "W4"):
    r = out[w]
    extra = {k: v for k, v in r.items() if k not in ("rss_start_mib", "logical_cpus", "read_mib", "write_mib", "cpu_s")}
    print(w, cards[w]["title"], "|", ", ".join(f"{k} {v}" for k, v in extra.items()))
