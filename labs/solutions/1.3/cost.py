"""What each layout of the whole archive costs per month in object storage.

    uv run python cost.py

The archive holds 2.4 million notes and the nightly job reads all of it every night. Stored one
object per note, every night is 2.4 million GET requests; stored as one object per month of
visits, it is a handful. Sizes are scaled from what you measured.
"""
import json
from pathlib import Path

from liftlab.common import prices, read_json, sar, write_json

ARCHIVE_NOTES = 2_400_000
NIGHTS = 30


def monthly_cost(gib_stored: float, objects_read_per_night: int) -> float:
    """Storage per GiB-month plus the GET requests of a month of nightly reads, from the price
    sheet's object_storage_per_gib_month and object_requests.get_per_1000."""
    p = prices()
    storage = gib_stored * p["object_storage_per_gib_month"]
    gets = objects_read_per_night * NIGHTS / 1000 * p["object_requests"]["get_per_1000"]
    return storage + gets


reads = {r["layout"]: r for r in read_json(Path("reads.json"))["rows"]}
per_note_plain = reads["3,000 in one file"]["mib"] / 3000 / 1024
per_note_gzip = reads["all, gzip"]["mib"] / reads["all, gzip"]["notes"] / 1024
layouts = {
    "one object per note": (per_note_plain * ARCHIVE_NOTES, ARCHIVE_NOTES),
    "one plain object per month (6)": (per_note_plain * ARCHIVE_NOTES, 6),
    "one gzip object per month (6)": (per_note_gzip * ARCHIVE_NOTES, 6),
}
out = {}
for name, (gib, objects) in layouts.items():
    out[name] = {"gib": round(gib, 3), "objects_read_per_night": objects, "monthly_sar": round(monthly_cost(gib, objects), 4)}
    print(f"{name:<32}{gib:7.3f} GiB {objects:>10,} GETs/night -> {sar(out[name]['monthly_sar'])} per month")
write_json(Path("results.json"), out)
