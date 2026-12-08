"""Run the tagging job once under the resource monitor and add one row to results.json.

    uv run python run_job.py --label before
    uv run python run_job.py --label after      (after you change tagger.py)
"""
import argparse
import hashlib
from pathlib import Path

import tagger
from liftlab.common import data_dir, machine, now, pick, read_json, write_json
from liftlab.monitor import Monitor

ap = argparse.ArgumentParser()
ap.add_argument("--label", required=True)
a = ap.parse_args()

limit = pick(None, 6000)
notes = tagger.load_notes(data_dir() / "notes.jsonl", limit)
with Monitor() as m:
    rows = tagger.run_serial(notes)
    tagger.write_tagged(Path("out/tagged.jsonl"), rows)
digest = hashlib.sha256("".join(r["category"] for r in rows).encode()).hexdigest()[:12]
row = {"label": a.label, "at": now(), "notes": len(notes), **m.summary,
       "notes_per_s": round(len(notes) / m.summary["wall_s"]), "categories_digest": digest}
res = read_json(Path("results.json")) if Path("results.json").exists() else {"machine": machine(), "runs": []}
res["runs"] = [r for r in res["runs"] if r["label"] != a.label] + [row]
write_json(Path("results.json"), res)
for k in ("notes", "wall_s", "cpu_s", "cpu_busy_cores", "rss_peak_mib", "read_mib", "write_mib", "notes_per_s"):
    print(f"{k:<16}{row[k]}")
