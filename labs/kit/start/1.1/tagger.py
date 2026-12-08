"""The tagging job as the operations team runs it tonight (lab 1.1: profile it before you change it).

The lift maintenance company's nightly job: tag each technician's visit note with a fault
category, count its words and hide any building access code.

The job is pure Python and spends its time in the processor, which makes it the workload of
Day 1. `tag_note` is the work for one note; the three runners below do the same work serially,
in a pool of threads and in a pool of processes.
"""
from __future__ import annotations

import json
import re
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

# the reference phrases of each fault category (the company's own coding scheme)
CATEGORIES = {
    "DOOR": ["door reopens before closing", "door operator belt worn", "door sensor dirty",
             "landing door lock misaligned", "car door slow to close", "door gibs worn"],
    "LEVELLING": ["car stops above floor level", "levelling error at landing", "car stops below floor",
                  "relevelling repeatedly", "floor position sensor drift", "step at landing sill"],
    "NOISE": ["noise from machine room", "rope squeal in shaft", "guide shoe scraping",
              "vibration in car during travel", "rattle from car panels", "humming from motor"],
    "CONTROLLER": ["controller fault code logged", "controller reset required", "call buttons not registering",
                   "display shows wrong floor", "controller board replaced", "car ignores hall calls"],
    "POWER": ["power supply tripped", "lift out of service after power cut", "fuse replaced in panel",
              "battery of emergency lowering flat", "voltage drop at start", "main switch found off"],
    "SAFETY": ["alarm button not working", "emergency light failed", "overspeed governor test",
               "car phone line silent", "safety gear inspection", "pit stop switch faulty"],
}

ACCESS_CODE = re.compile(r"\bAC-[A-Z0-9]{4}\b")
PUNCT = re.compile(r"[^\w\s-]")
SPACES = re.compile(r"\s+")


def trigrams(text: str) -> set[str]:
    t = f"  {text} "
    return {t[i : i + 3] for i in range(len(t) - 2)}


PROFILES = {cat: [trigrams(p) for p in phrases] for cat, phrases in CATEGORIES.items()}


def normalise(text: str) -> str:
    """Lower case, no punctuation, single spaces, access codes hidden."""
    text = ACCESS_CODE.sub("[code]", text)
    text = PUNCT.sub(" ", text.lower())
    return SPACES.sub(" ", text).strip()


def score(clean: str) -> tuple[str, float]:
    """The category whose reference phrases share the most character trigrams with a note that
    is already normalised."""
    grams = trigrams(clean)
    best, best_s = "OTHER", 0.0
    for cat, phrases in CATEGORIES.items():
        profiles = [trigrams(p) for p in phrases]
        for prof in profiles:
            s = len(grams & prof) / len(prof)
            if s > best_s:
                best, best_s = cat, s
    return best, round(best_s, 3)


def tag_note(note: dict) -> dict:
    clean = normalise(note["text"])
    category, confidence = score(clean)
    return {
        "note_id": note["note_id"],
        "building": note["building"],
        "category": category if confidence >= 0.35 else "OTHER",
        "confidence": confidence,
        "words": len(clean.split()),
        "had_code": bool(ACCESS_CODE.search(note["text"])),
    }


def tag_chunk(notes: list[dict]) -> list[dict]:
    return [tag_note(n) for n in notes]


def chunks(items: list, size: int):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def run_serial(notes: list[dict]) -> list[dict]:
    return tag_chunk(notes)


def run_threads(notes: list[dict], workers: int, chunk: int = 500) -> list[dict]:
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return [r for part in ex.map(tag_chunk, chunks(notes, chunk)) for r in part]


def run_processes(notes: list[dict], workers: int, chunk: int = 500) -> list[dict]:
    with ProcessPoolExecutor(max_workers=workers) as ex:
        return [r for part in ex.map(tag_chunk, chunks(notes, chunk)) for r in part]


def load_notes(path: Path, limit: int | None = None) -> list[dict]:
    out = []
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            out.append(json.loads(line))
            if limit and len(out) >= limit:
                break
    return out


def write_tagged(path: Path, rows: list[dict]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
