"""Set up the stand-in tenancy for one Day 4 lab, so that no lab depends on another.

Each lab's prepare.py calls prepare() with what that lab starts from. It empties the stand-in
tenancy first: on a real tenancy your trainer's sheet says what already exists instead.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from . import cloud
from .common import data_dir, quick, workspace

NOTES_BUCKET = "lift-notes-a"
PACKAGE_FILES = ("__init__.py", "common.py", "jobs.py", "cloud.py")


def copy_package(job: Path) -> None:
    """The job's folder gets its own copy of the four liftlab modules it imports, so that the
    folder is a complete build context for an image."""
    target = job / "liftlab"
    target.mkdir(parents=True, exist_ok=True)
    for name in PACKAGE_FILES:
        shutil.copy2(Path(cloud.__file__).parent / name, target / name)


def upload_notes(parts: int = 6) -> int:
    """The night's notes, in parts, into the notes bucket of Region A, classified restricted:
    some notes hold building access codes."""
    lines = (data_dir() / "notes.jsonl").read_text(encoding="utf-8").splitlines(keepends=True)
    size = -(-len(lines) // parts)
    tmp = workspace() / ".liftcloud" / "upload"
    tmp.mkdir(parents=True, exist_ok=True)
    for i in range(parts):
        f = tmp / f"part-{i:03d}.jsonl"
        f.write_text("".join(lines[i * size:(i + 1) * size]), encoding="utf-8", newline="\n")
        cloud.main(["put", NOTES_BUCKET, f"notes/{f.name}", str(f), "--class", "restricted"])
    shutil.rmtree(tmp, ignore_errors=True)
    return len(lines)


def prepare(folder: Path, *, notes: bool = True, image: str | None = None, role: tuple[str, Path] | None = None,
            idle: bool = False) -> None:
    folder = Path(folder)
    cloud.main(["reset"])
    if idle:
        cloud.main(["scenario", "load", "idle"])
    if notes:
        cloud.main(["bucket", "create", NOTES_BUCKET, "--region", "A"])
        n = upload_notes()
        print(f"{n:,} notes in {NOTES_BUCKET}/notes/ ({'quick' if quick() else 'full'} size)")
    if (folder / "job").is_dir():
        copy_package(folder / "job")
    if image:
        cloud.main(["image", "push", image, "--context", str(folder / "job")])
    if role:
        cloud.main(["role", "create", role[0], "--policy", str(role[1])])
