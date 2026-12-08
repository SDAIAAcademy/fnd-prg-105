# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Run every reference solution the way a participant would, and its lab check.

    uv run labs/solutions/run_all.py --work FOLDER                # every lab, full sizes
    uv run labs/solutions/run_all.py --work FOLDER --quick 3.3    # one lab, small sizes

It builds a fresh workspace in FOLDER (which must not exist yet), syncs its environment, lays
each reference answer over the lab's starting state, runs the steps the lab page names
(solutions/<id>/RUN, one command per line, from the lab's folder; a line that starts
with ! is a step the lab runs to watch it fail) and then the lab's own check.
Labs that call the mock API start it inside their own process (--self-serve), so nothing is
left running. The cloud labs use the local stand-in tenancy. The last line counts the labs that
pass.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

SOL = Path(__file__).resolve().parent
LABS = SOL.parent


def order(name: str):
    return [int(x) for x in name.split(".")] if name[0].isdigit() else [99]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("ids", nargs="*")
    a = ap.parse_args()
    work: Path = a.work.resolve()
    if work.exists():
        print(f"{work.name} exists: give a folder that does not exist yet")
        return 2
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    if a.quick:
        env["LIFTLAB_QUICK"] = "1"
    setup = ["uv", "run", "--no-project", str(LABS / "kit" / "setup.py"), "--out", str(work)] + (["--quick"] if a.quick else [])
    subprocess.run(setup, check=True)
    shutil.copy2(work / ".env.example", work / ".env")
    subprocess.run(["uv", "sync", "--quiet"], cwd=work, check=True, env=env)
    found = [p.name for p in SOL.iterdir() if p.is_dir() and (p / "RUN").exists()]
    ids = a.ids or sorted(found, key=order)
    passed = 0
    for lab in ids:
        src = SOL / lab
        if not (src / "RUN").exists():
            print(f"{lab}: no reference solution")
            continue
        t0 = time.perf_counter()
        for f in src.rglob("*"):
            if f.is_file() and f.name != "RUN" and "__pycache__" not in f.parts:
                target = work / lab / f.relative_to(src)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, target)
        ok = True
        for step in (src / "RUN").read_text(encoding="utf-8").splitlines():
            if step.strip() and not step.startswith("#"):
                expect_fail = step.startswith("!")  # a step the lab runs to watch it fail
                step = step.lstrip("! ")
                print(f"[{lab}] $ {step}{'   (expected to fail)' if expect_fail else ''}", flush=True)
                rc = subprocess.run(step, shell=True, cwd=work / lab, env=env).returncode
                if expect_fail and rc == 0:
                    print(f"[{lab}] this step should have failed: {step}")
                    ok = False
                    break
                if rc != 0 and not expect_fail:
                    print(f"[{lab}] step failed: {step}")
                    ok = False
                    break
        p = subprocess.run(["uv", "run", "python", "lab.py", "check", lab], cwd=work, env=env)
        ok = ok and p.returncode == 0
        passed += ok
        print(f"[{lab}] {'PASS' if ok else 'FAIL'} in {time.perf_counter() - t0:.0f} s", flush=True)
    print(f"solutions: {passed} of {len(ids)} labs pass{' (quick mode)' if a.quick else ''}")
    return 0 if passed == len(ids) else 1


if __name__ == "__main__":
    sys.exit(main())
