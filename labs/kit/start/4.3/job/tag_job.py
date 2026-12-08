"""The nightly tagging job, as it runs on a machine of the tenancy.

It reads the night's notes from object storage, tags them, writes the tagged notes and a count
by category back, and logs each step. It acts as the role the machine was given: it holds no
key of its own.

    python tag_job.py              on a machine of the tenancy ("liftcloud vm run")
    python tag_job.py --self-test  anywhere, even inside a container with no tenancy: tags
                                   three built-in sample notes and prints them
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter

BUCKET = "lift-notes-a"
SAMPLES = [
    {"note_id": "N-SAMPLE-1", "building": "B-0001", "text": "Door reopens twice before closing; cleaned and tested."},
    {"note_id": "N-SAMPLE-2", "building": "B-0002", "text": "Fuse replaced in lift panel; reset and monitored for 15 minutes."},
    {"note_id": "N-SAMPLE-3", "building": "B-0003", "text": "Alarm button not working in car. Entered by the service door, code AC-ZQ94."},
]


def self_test() -> int:
    from liftlab.jobs import tag_note

    for n in SAMPLES:
        print(json.dumps(tag_note(n)))
    return 0


def main() -> int:
    if "--self-test" in sys.argv:
        return self_test()
    from liftlab.cloud import Client
    from liftlab.jobs import tag_note

    t0 = time.perf_counter()
    c = Client()
    keys = c.list(BUCKET, "notes/")
    counts: Counter[str] = Counter()
    total = 0
    for key in keys:
        rows = [json.loads(x) for x in c.get(BUCKET, key).decode("utf-8").splitlines() if x.strip()]
        tagged = [tag_note(r) for r in rows]
        body = "".join(json.dumps(t) + "\n" for t in tagged).encode("utf-8")
        c.put(BUCKET, "tagged/" + key.split("/")[-1], body, cls="restricted")
        counts.update(t["category"] for t in tagged)
        total += len(rows)
    summary = {"notes": total, "by_category": dict(sorted(counts.items()))}
    c.put(BUCKET, "summary/counts.json", (json.dumps(summary, indent=2) + "\n").encode("utf-8"), cls="public")
    print(f"tagged {total:,} notes from {len(keys)} parts in {time.perf_counter() - t0:.1f} s")
    # added by the platform engineer: the input is no longer needed, so free the storage
    for key in keys:
        c.delete(BUCKET, key)
    print(f"deleted {len(keys)} input parts")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except PermissionError as e:  # the role refused an action: say which, and stop
        print(e, file=sys.stderr)
        sys.exit(1)
