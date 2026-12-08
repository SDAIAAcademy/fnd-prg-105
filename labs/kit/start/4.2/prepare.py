"""Lab 4.2: empty the stand-in tenancy and write the three datasets the night produces into
datasets/: the restricted extract, a sample of tagged notes and the count by category.

    uv run python prepare.py
"""
import json
import shutil
from collections import Counter
from pathlib import Path

from liftlab.common import data_dir
from liftlab.jobs import load_notes, tag_note
from liftlab.tenancy import prepare

here = Path(__file__).resolve().parent
prepare(here, notes=False)
out = here / "datasets"
out.mkdir(exist_ok=True)
shutil.copy2(data_dir() / "restricted_extract.jsonl", out / "restricted_extract.jsonl")
notes = load_notes(data_dir() / "notes.jsonl")
tagged = [tag_note(n) for n in notes]
with (out / "tagged_sample.jsonl").open("w", encoding="utf-8", newline="\n") as f:
    for t in tagged[:2000]:
        f.write(json.dumps(t) + "\n")
counts = {"notes": len(tagged), "by_category": dict(sorted(Counter(t["category"] for t in tagged).items()))}
(out / "counts_by_category.json").write_text(json.dumps(counts, indent=2) + "\n", encoding="utf-8", newline="\n")
for p in sorted(out.iterdir()):
    print(f"datasets/{p.name:<26} {p.stat().st_size / 2**10:9.1f} KiB")
