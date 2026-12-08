"""The capstone's batch runner: send each synthetic note to a local model runtime and log
everything the sizing note needs to be checked against.

    uv run python run_batch.py --limit 50                  a sample, to measure before sizing
    uv run python run_batch.py                             all 1,200 notes
    uv run python run_batch.py --self-serve-standin        rehearse with the scripted stand-in

The runtime is any server that answers POST <url>/completions in the common completions shape:
llama.cpp's server (default url http://127.0.0.1:8080/v1) or Ollama (http://127.0.0.1:11434/v1).
Give its process number with --runtime-pid so that the runner records the RUNTIME's memory, not
its own. Every request gets a timeout and up to two retries with back-off (Day 3). The log has
one line per request with a timestamp; the summary has the totals. Nothing here holds a key.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import psutil

from liftlab.common import RunLog, data_dir, now, write_json

CATEGORIES = "DOOR, LEVELLING, NOISE, CONTROLLER, POWER, SAFETY"


def prompt_for(text: str) -> str:
    return f"Visit note: {text}\nFault category (one of {CATEGORIES}):"


def post(url: str, body: dict, timeout: float) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def model_name(base: str) -> str:
    try:
        with urllib.request.urlopen(base + "/models", timeout=5) as r:
            data = json.loads(r.read()).get("data", [])
            return data[0]["id"] if data else "unknown"
    except (urllib.error.URLError, OSError, ValueError, KeyError):
        return "unknown"


class MemoryWatch:
    """Samples the resident memory of the runtime process and its children every half second."""

    def __init__(self, pid: int | None):
        self.proc = psutil.Process(pid) if pid else None
        self.peak = 0
        self.first = None
        self._stop = threading.Event()

    def _loop(self):
        while not self._stop.wait(0.5):
            self.sample()

    def sample(self):
        if self.proc:
            rss = 0
            try:  # the process and its children: on Windows a virtual environment's python starts a child
                for p in [self.proc, *self.proc.children(recursive=True)]:
                    rss += p.memory_info().rss
            except psutil.Error:
                return
            self.first = rss if self.first is None else self.first
            self.peak = max(self.peak, rss)

    def __enter__(self):
        self.sample()
        self.t = threading.Thread(target=self._loop, daemon=True)
        self.t.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        self.t.join()
        self.sample()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default=os.environ.get("LIFTLAB_MODEL_URL", "http://127.0.0.1:8080/v1"))
    ap.add_argument("--model", default=None, help="the model name the runtime knows; default: the first it lists")
    ap.add_argument("--notes", type=Path, default=None, help="default: data/notes_capstone.jsonl")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--concurrency", type=int, default=1)
    ap.add_argument("--max-tokens", type=int, default=8)
    ap.add_argument("--timeout", type=float, default=30.0)
    ap.add_argument("--runtime-pid", type=int, default=None)
    ap.add_argument("--self-serve-standin", action="store_true", help="start the scripted stand-in, use it, stop it")
    ap.add_argument("--standin-params", type=int, default=260_000)
    ap.add_argument("--standin-format", default="f32")
    ap.add_argument("--log", type=Path, default=Path("run_log.jsonl"))
    ap.add_argument("--summary", type=Path, default=Path("run_summary.json"))
    a = ap.parse_args()

    standin = None
    if a.self_serve_standin:
        standin = subprocess.Popen([sys.executable, "-m", "liftlab.standin", "--params", str(a.standin_params),
                                    "--format", a.standin_format, "--port", "8080"], stdout=subprocess.PIPE, text=True)
        standin.stdout.readline()  # its ready line
        a.url, a.runtime_pid = "http://127.0.0.1:8080/v1", standin.pid
    try:
        notes = [json.loads(x) for x in (a.notes or data_dir() / "notes_capstone.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        notes = notes[: a.limit] if a.limit else notes
        log = RunLog(a.log)
        model = a.model or model_name(a.url)
        log("batch_start", model=model, notes=len(notes), concurrency=a.concurrency, max_tokens=a.max_tokens,
            runtime_pid_given=bool(a.runtime_pid), host=a.url.split("/")[2])

        def one(n: dict) -> dict:
            body = {"model": model, "prompt": prompt_for(n["text"]), "max_tokens": a.max_tokens, "temperature": 0}
            for attempt in range(1, 4):
                t0 = time.perf_counter()
                try:
                    r = post(a.url + "/completions", body, a.timeout)
                    u = r.get("usage", {})
                    rec = {"note_id": n["note_id"], "attempt": attempt, "ok": True, "ms": round(1000 * (time.perf_counter() - t0), 1),
                           "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"),
                           "answer": r["choices"][0]["text"].strip()[:40]}
                    log("request", **rec)
                    return rec
                except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
                    log("request", note_id=n["note_id"], attempt=attempt, ok=False, ms=round(1000 * (time.perf_counter() - t0), 1),
                        error=type(e).__name__)
                    time.sleep(random.uniform(0, min(4.0, 0.5 * 2 ** (attempt - 1))))
            return {"note_id": n["note_id"], "ok": False}

        started = now()
        t0 = time.perf_counter()
        with MemoryWatch(a.runtime_pid) as mem, ThreadPoolExecutor(a.concurrency) as ex:
            results = list(ex.map(one, notes))
        wall = time.perf_counter() - t0
        ok = [r for r in results if r.get("ok")]
        summary = {
            "model": model, "started_at": started, "ended_at": now(), "notes": len(notes), "ok": len(ok),
            "failed": len(notes) - len(ok), "wall_s": round(wall, 2), "notes_per_s": round(len(ok) / wall, 2) if wall else None,
            "prompt_tokens": sum(r.get("prompt_tokens") or 0 for r in ok),
            "completion_tokens": sum(r.get("completion_tokens") or 0 for r in ok),
            "median_ms": sorted(r["ms"] for r in ok)[len(ok) // 2] if ok else None,
            "runtime_rss_start_mib": round(mem.first / 2**20, 1) if mem.first else None,
            "runtime_rss_peak_mib": round(mem.peak / 2**20, 1) if mem.peak else None,
            "concurrency": a.concurrency, "max_tokens": a.max_tokens,
        }
        log("batch_end", **{k: v for k, v in summary.items() if k not in ("started_at", "ended_at")})
        write_json(a.summary, summary)
        print(json.dumps(summary, indent=2))
        return 0 if not summary["failed"] else 1
    finally:
        if standin:
            standin.terminate()
            standin.wait(timeout=10)


if __name__ == "__main__":
    sys.exit(main())
