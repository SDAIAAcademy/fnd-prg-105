"""Store the same notes in three layouts, then read each back and time it.

    uv run python layouts.py write
    uv run python layouts.py read

Reads right after a write come from the operating system's page cache (memory), so the times
show the cost of opening files and decoding bytes more than the speed of the disk. Times depend
on this machine and its file system.
"""
import gzip
import json
import shutil
import sys
import time
from pathlib import Path

from liftlab.common import data_dir, machine, now, write_json

L = Path("layouts")


def write() -> None:
    if L.exists():
        shutil.rmtree(L)
    (L / "small").mkdir(parents=True)
    shutil.copy2(data_dir() / "notes.jsonl", L / "all.jsonl")
    with open(L / "all.jsonl", "rb") as src, gzip.open(L / "all.jsonl.gz", "wb", compresslevel=6) as dst:
        shutil.copyfileobj(src, dst)
    with open(L / "all.jsonl", encoding="utf-8") as f:
        first = [next(f) for _ in range(3000)]
    (L / "first3000.jsonl").write_text("".join(first), encoding="utf-8")
    for line in first:
        note = json.loads(line)
        (L / "small" / f"{note['note_id']}.json").write_text(line, encoding="utf-8")
    for p in sorted(L.rglob("*")):
        if p.is_file() and p.parent == L:
            print(f"{p.name:<18}{p.stat().st_size / 2**20:8.2f} MiB")
    print(f"{'small/':<18}{sum(p.stat().st_size for p in (L / 'small').iterdir()) / 2**20:8.2f} MiB in 3,000 files")


def read_one_file(path: Path) -> int:
    n = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            json.loads(line)
            n += 1
    return n


def read_gzip(path: Path) -> int:
    n = 0
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            json.loads(line)
            n += 1
    return n


def read_small_files(folder: Path) -> int:
    """Open every file in the folder, parse its one note, and return how many notes you read."""
    n = 0
    for p in folder.iterdir():
        with open(p, encoding="utf-8") as f:
            json.loads(f.read())
        n += 1
    return n


def timed(label: str, fn, path: Path, size_bytes: int) -> dict:
    best = None
    for _ in range(2):
        t = time.perf_counter()
        n = fn(path)
        s = time.perf_counter() - t
        best = s if best is None else min(best, s)
    return {"layout": label, "notes": n, "seconds": round(best, 4), "mib": round(size_bytes / 2**20, 2),
            "notes_per_s": round(n / best), "mib_per_s": round(size_bytes / 2**20 / best, 1)}


def read() -> None:
    small_bytes = sum(p.stat().st_size for p in (L / "small").iterdir())
    rows = [
        timed("3,000 small files", read_small_files, L / "small", small_bytes),
        timed("3,000 in one file", read_one_file, L / "first3000.jsonl", (L / "first3000.jsonl").stat().st_size),
        timed("all, plain", read_one_file, L / "all.jsonl", (L / "all.jsonl").stat().st_size),
        timed("all, gzip", read_gzip, L / "all.jsonl.gz", (L / "all.jsonl.gz").stat().st_size),
    ]
    for r in rows:
        print(f"{r['layout']:<20}{r['notes']:>7} notes {r['seconds']:>8.3f} s {r['notes_per_s']:>9} notes/s {r['mib']:>7.2f} MiB {r['mib_per_s']:>7.1f} MiB/s")
    write_json(Path("reads.json"), {"at": now(), "machine": machine(), "rows": rows})


if __name__ == "__main__":
    {"write": write, "read": read}[sys.argv[1]]()
