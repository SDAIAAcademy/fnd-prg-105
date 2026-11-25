"""Measure every weight file every way, each in its own process, and add the rows to measure.json.

    uv run python measure.py --label before
    uv run python measure.py --label after      (after you fix loader.py)
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from liftlab.common import machine, now, write_json

ap = argparse.ArgumentParser()
ap.add_argument("--label", required=True)
label = ap.parse_args().label
WAYS = ["read", "loader", "mmap", "mmap-touched"]
rows = []
for f in sorted(Path("weights").glob("*.npy")):
    size = f.stat().st_size / 2**20
    for way in WAYS:
        out = subprocess.run([sys.executable, "load_one.py", f"weights/{f.name}", way], capture_output=True, text=True, check=True)
        r = json.loads(out.stdout)
        r["file_mib"] = round(size, 1)
        r["label"] = label
        rows.append(r)
        print(f"{f.name:<12}{way:<14}{r['dtype']:<9} file {size:7.1f} MiB  added {r['added_mib']:7.1f} MiB  {r['seconds']:.3f} s")
old = json.loads(Path("measure.json").read_text(encoding="utf-8")) if Path("measure.json").exists() else {"rows": []}
rows = [r for r in old["rows"] if r["label"] != label] + rows
write_json(Path("measure.json"), {"at": now(), "machine": machine(), "rows": rows})
