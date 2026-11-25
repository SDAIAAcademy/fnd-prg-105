"""Run the tagging job serially, with threads and with processes, under the monitor.

    uv run python compare.py --mode serial
    uv run python compare.py --mode threads --workers 1 2 4 8
    uv run python compare.py --mode processes --workers 1 2 4 8

Each run adds a row to runs.json (a run with the same mode and workers replaces the old row).
Times depend on this machine and on what else it is doing: close other heavy programs.
"""
import argparse
import hashlib
from pathlib import Path

from liftlab import jobs
from liftlab.common import data_dir, machine, now, pick, read_json, write_json
from liftlab.monitor import Monitor


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["serial", "threads", "processes"], required=True)
    ap.add_argument("--workers", type=int, nargs="*", default=[1])
    a = ap.parse_args()
    notes = jobs.load_notes(data_dir() / "notes.jsonl", pick(None, 6000))
    res = read_json(Path("runs.json")) if Path("runs.json").exists() else {"machine": machine(), "runs": []}
    for w in ([1] if a.mode == "serial" else a.workers):
        with Monitor() as m:
            if a.mode == "serial":
                rows = jobs.run_serial(notes)
            elif a.mode == "threads":
                rows = jobs.run_threads(notes, w)
            else:
                rows = jobs.run_processes(notes, w)
        digest = hashlib.sha256("".join(r["category"] for r in rows).encode()).hexdigest()[:12]
        row = {"mode": a.mode, "workers": w, "at": now(), "notes": len(notes), **m.summary, "categories_digest": digest}
        res["runs"] = [r for r in res["runs"] if (r["mode"], r["workers"]) != (a.mode, w)] + [row]
        print(f"{a.mode:<10}{w:>3} workers  {m.summary['wall_s']:7.2f} s  busy cores {m.summary['cpu_busy_cores']:5.2f}  peak {m.summary['rss_peak_mib']:7.1f} MiB")
    write_json(Path("runs.json"), res)


if __name__ == "__main__":  # needed for process pools on Windows and macOS
    main()
