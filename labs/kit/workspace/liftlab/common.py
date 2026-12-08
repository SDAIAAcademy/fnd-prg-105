"""Shared helpers of the lab workspace: where things are, quick mode, the price sheet, logs.

Every lab of the course ends with a cost figure. The prices come from one file,
data/price_sheet.json, which is the course's own training price sheet: illustrative numbers in
Saudi riyals, not the price list of any provider. Your tenancy's own prices replace them.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import platform
import sys
from pathlib import Path


def workspace() -> Path:
    """The workspace root: the first folder upwards that holds lab.py and data/."""
    here = Path.cwd().resolve()
    for p in (here, *here.parents):
        if (p / "lab.py").exists() and (p / "data").is_dir():
            return p
    raise SystemExit("run this from inside the lab workspace (the folder that holds lab.py)")


def load_env() -> None:
    """Read KEY=value lines from the workspace's .env into the environment, without overwriting
    what is already set. Copy .env.example to .env once; .env never goes into git."""
    p = workspace() / ".env"
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def data_dir() -> Path:
    return workspace() / "data"


def quick() -> bool:
    """LIFTLAB_QUICK=1 makes every lab use the small sizes (the solution runs use it too)."""
    return os.environ.get("LIFTLAB_QUICK", "") not in ("", "0")


def pick(full, small):
    return small if quick() else full


def now() -> str:
    """A timestamp for logs: ISO 8601 in UTC, to the millisecond."""
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def machine() -> dict:
    import psutil

    return {
        "logical_cpus": psutil.cpu_count(logical=True),
        "physical_cpus": psutil.cpu_count(logical=False),
        "memory_gib": round(psutil.virtual_memory().total / 2**30, 1),
        "system": platform.system(),
        "python": platform.python_version(),
        "gil_enabled": getattr(sys, "_is_gil_enabled", lambda: True)(),
    }


def prices() -> dict:
    return json.loads((data_dir() / "price_sheet.json").read_text(encoding="utf-8"))


def vm_cost(size: str, seconds: float) -> float:
    """Cost of a virtual machine of a given size for a number of seconds: billed per second,
    with a one-minute minimum, at the training price sheet's hourly rate."""
    rate = prices()["vm"][size]["per_hour"]
    return round(max(seconds, prices()["vm_minimum_seconds"]) / 3600 * rate, 6)


def sar(x: float) -> str:
    """A cost as text. Small costs keep four decimals so that they do not round to zero."""
    return f"{x:.4f} SAR" if x < 1 else f"{x:.2f} SAR"


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def read_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


class RunLog:
    """An append-only log of JSON lines, one event per line, each with a timestamp. Paths are
    written relative to the workspace, never as absolute paths."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def __call__(self, event: str, **fields) -> None:
        rec = {"at": now(), "event": event, **fields}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def table(rows: list[dict], cols: list[str]) -> str:
    """A plain text table for the terminal."""
    widths = [max(len(c), *(len(str(r.get(c, ""))) for r in rows)) for c in cols]
    line = "  ".join(c.ljust(w) for c, w in zip(cols, widths))
    out = [line, "  ".join("-" * w for w in widths)]
    for r in rows:
        out.append("  ".join(str(r.get(c, "")).ljust(w) for c, w in zip(cols, widths)))
    return "\n".join(out)
