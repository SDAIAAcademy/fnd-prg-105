"""Carry out plan.json on the stand-in tenancy: create its buckets, upload each dataset with its
class, and write placed.json. It starts from an empty stand-in each time, so you can change the
plan and run it again. A placement the company's rule refuses is printed and left out.

    uv run python place.py
"""
import contextlib
import io
from pathlib import Path

from liftlab import cloud
from liftlab.common import read_json, write_json

here = Path(__file__).resolve().parent
plan = read_json(here / "plan.json")
cloud.main(["reset"])
for name, b in plan["buckets"].items():
    cloud.main(["bucket", "create", name, "--region", b["region"]] + (["--public"] if b.get("public") else []))
rows = []
for ds, p in plan["datasets"].items():
    f = here / "datasets" / ds
    b = plan["buckets"][p["bucket"]]
    row = {"dataset": ds, "bucket": p["bucket"], "region": b["region"], "public": bool(b.get("public")),
           "class": p["class"], "bytes": f.stat().st_size}
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            cloud.main(["put", p["bucket"], ds, str(f), "--class", p["class"]])
        row["status"] = "placed"
    except SystemExit as e:
        row["status"] = str(e)
    print(f"{ds:<26} -> {p['bucket']} (Region {b['region']}{', public' if b.get('public') else ''}) as {p['class']}: {row['status']}")
    rows.append(row)
write_json(here / "placed.json", rows)
refused = sum(r["status"] != "placed" for r in rows)
print(f"{len(rows) - refused} placed, {refused} refused; placed.json written")
