# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Build the lab workspace of the course: one folder per lab, the synthetic data, the lab
package (liftlab) and one Python project for all of them. From the course folder:

    uv run labs/kit/setup.py                  # writes ../fnd-prg-105-labs beside the course
    uv run labs/kit/setup.py --out FOLDER     # or a folder of your choice
    uv run labs/kit/setup.py --quick          # 6,000 notes in place of 60,000

An existing folder is completed, never overwritten: a lab folder that is already there is left as
it is. To start a lab again: "uv run lab.py start <id> --discard" inside the workspace.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
COURSE = KIT.parents[1]
sys.path.insert(0, str(KIT))

import data  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=COURSE.parent / "fnd-prg-105-labs")
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    out: Path = a.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    ws = KIT / "workspace"
    for item in ws.iterdir():
        if item.name in ("__pycache__", ".venv"):
            continue
        target = out / item.name
        if item.is_dir():
            if target.exists():
                shutil.rmtree(target)  # the package is the kit's: always the latest copy
            shutil.copytree(item, target, ignore=shutil.ignore_patterns("__pycache__"))
        elif not target.exists() or item.name in ("lab.py",):
            shutil.copy2(item, target)
    kit_copy = out / "_kit"
    if kit_copy.exists():
        shutil.rmtree(kit_copy)
    shutil.copytree(KIT / "start", kit_copy / "start", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy2(KIT / "checks.py", kit_copy / "checks.py")
    counts = data.write_all(out / "data", large=not a.quick)
    made = []
    for start in sorted((KIT / "start").iterdir()):
        target = out / start.name
        if not target.exists():
            shutil.copytree(start, target, ignore=shutil.ignore_patterns("__pycache__"))
            made.append(start.name)
    print(f"workspace {out.name}: {len(made)} new lab folders, {counts['notes']:,} notes")
    print("next: cd into it, copy .env.example to .env, then: uv sync, then: uv run lab.py list")
    return 0


if __name__ == "__main__":
    sys.exit(main())
