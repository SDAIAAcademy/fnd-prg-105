"""The lab tool of the workspace.

    uv run lab.py list              the labs and whether each folder exists
    uv run lab.py machine           what this computer has: processors, memory, Python
    uv run lab.py start 1.3         write the starting files of a lab (again: add --discard)
    uv run lab.py check 1.3         check the files a lab asks for

A check says what is missing or inconsistent. It never prints an answer.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
START = ROOT / "_kit" / "start"


def checks():
    spec = importlib.util.spec_from_file_location("checks", ROOT / "_kit" / "checks.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    sub.add_parser("machine")
    s = sub.add_parser("start"); s.add_argument("id"); s.add_argument("--discard", action="store_true")
    c = sub.add_parser("check"); c.add_argument("id")
    a = ap.parse_args()
    if a.cmd == "list":
        for d in sorted(START.iterdir(), key=lambda p: [int(x) if x.isdigit() else 99 for x in p.name.split(".")]):
            print(f"{d.name:<9}{'ready' if (ROOT / d.name).exists() else 'not started'}")
        return 0
    if a.cmd == "machine":
        from liftlab.common import machine

        print(json.dumps(machine(), indent=2))
        return 0
    if a.cmd == "start":
        src, dst = START / a.id, ROOT / a.id
        if not src.is_dir():
            print(f"no lab {a.id}")
            return 2
        if dst.exists() and not a.discard:
            print(f"{a.id} exists; add --discard to replace it with the starting files")
            return 1
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        print(f"{a.id}: starting files written")
        return 0
    if a.cmd == "check":
        fn = getattr(checks(), "check_" + a.id.replace(".", "_"), None)
        if fn is None:
            print(f"no check for {a.id}")
            return 2
        problems = fn(ROOT / a.id, ROOT)
        for p in problems:
            print(f"- {p}")
        print(f"check {a.id}: {'PASS' if not problems else f'{len(problems)} to fix'}")
        return 0 if not problems else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
