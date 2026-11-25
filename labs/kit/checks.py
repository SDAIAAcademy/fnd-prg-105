"""The checks of the labs, run by "uv run lab.py check <id>".

A check reads the files a lab asks for and reports what is missing or inconsistent. Where a lab
has one right answer (the labels of a trace, the limit of a workload), the check holds only
salted hashes of the answers and reports how many match: it never contains or prints an answer.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

SALT = "fnd-prg-105"


def h(*parts: str) -> str:
    return hashlib.sha256("|".join((SALT, *parts)).encode()).hexdigest()[:16]


def estimate(folder: Path, problems: list[str], name: str = "estimate.md") -> dict:
    p = folder / name
    if not p.exists():
        problems.append(f"{name} is missing: write your estimate first, with the AI assistant off")
        return {}
    vals = {}
    for line in p.read_text(encoding="utf-8").splitlines():
        m = re.match(r"-\s*([\w ()]+?)\s*:\s*(.*)$", line)
        if m:
            vals[m.group(1).split(" (")[0].strip()] = m.group(2).strip()
    empty = [k for k, v in vals.items() if v in ("", "?")]
    if empty:
        problems.append(f"{name}: still empty: {', '.join(empty)}")
    return vals


def load(folder: Path, name: str, problems: list[str]):
    p = folder / name
    if not p.exists():
        problems.append(f"{name} is missing: run the step that writes it")
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        problems.append(f"{name} is not valid JSON ({e.msg}, line {e.lineno})")
        return None


def lines(folder: Path, name: str, problems: list[str]) -> list[dict]:
    p = folder / name
    if not p.exists():
        problems.append(f"{name} is missing")
        return []
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def prices(root: Path) -> dict:
    return json.loads((root / "data" / "price_sheet.json").read_text(encoding="utf-8"))


def vm_cost(root: Path, size: str, seconds: float) -> float:
    p = prices(root)
    return max(seconds, p["vm_minimum_seconds"]) / 3600 * p["vm"][size]["per_hour"]


def near(a: float, b: float, rel: float = 0.02) -> bool:
    return abs(a - b) <= rel * max(abs(a), abs(b), 1e-9)


def filled(folder: Path, name: str, problems: list[str], min_words: int = 25) -> str:
    p = folder / name
    if not p.exists():
        problems.append(f"{name} is missing")
        return ""
    t = p.read_text(encoding="utf-8")
    words = len(re.sub(r"<!--.*?-->", " ", t, flags=re.S).split())
    if "TODO" in t or words < min_words:
        problems.append(f"{name}: write your explanation in place of each TODO (at least {min_words} words)")
    return t


def teardown(folder: Path, problems: list[str]) -> None:
    rec = load(folder, "teardown.json", problems)
    if rec is None:
        return
    if rec.get("remaining"):
        problems.append(f"teardown.json: {len(rec['remaining'])} resources still running: tear them down and write the record again")
    if not rec.get("deleted"):
        problems.append("teardown.json: the record deletes nothing: did the lab create its resources?")


# ------------------------------------------------------------------ Day 1

def check_1_1(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    res = load(f, "results.json", pr)
    if res:
        runs = {r["label"]: r for r in res.get("runs", [])}
        if not {"before", "after"} <= set(runs):
            pr.append("results.json needs a run labelled before and a run labelled after")
        else:
            b, a = runs["before"], runs["after"]
            if b["categories_digest"] != a["categories_digest"]:
                pr.append("the categories changed between before and after: a faster job must give the same answers")
            # processor seconds, not wall seconds: they move less when other programs compete
            if a["cpu_s"] > 0.8 * b["cpu_s"] * a["notes"] / b["notes"]:
                pr.append("the after run does not use clearly less processor time: look again at the profile for work repeated for every note")
            for r in (b, a):
                if "monthly_cost_sar" not in r:
                    pr.append("run cost.py to add the monthly cost")
                    break
                want = vm_cost(root, "s2", r["wall_s"] / r["notes"] * 2_400_000) * 30
                if not near(r["monthly_cost_sar"], want):
                    pr.append(f"the monthly cost of the {r['label']} run does not follow from its time and the price sheet")
    if not (f / "profile.txt").exists():
        pr.append("profile.txt is missing: run profile_job.py")
    return pr


def check_1_2(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    sw = load(f, "sweep.json", pr)
    res = load(f, "results.json", pr)
    if sw and res:
        rows = sw["rows"]
        if len(rows) < 5:
            pr.append("sweep.json has fewer than five sizes: run sweep.py to the end")
        base = rows[0]["random_ns"]
        want = next((r["size_kib"] for r in rows if r["random_ns"] >= 3 * base), rows[-1]["size_kib"])
        if res.get("cliff_kib") != want:
            pr.append("cliff_kib does not follow the rule in cliff_size's docstring for your own sweep")
        big = rows[-1]
        if not near(res.get("sequential_gib_s", 0), 8 / (big["sequential_ns"] * 1e-9) / 2**30, 0.02):
            pr.append("sequential_gib_s does not follow from the largest size's time per element")
        if not near(res.get("random_gib_s", 0), 8 / (big["random_ns"] * 1e-9) / 2**30, 0.02):
            pr.append("random_gib_s does not follow from the largest size's time per element")
    filled(f, "cliff.md", pr, 60)
    return pr


def check_1_3(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    rd = load(f, "reads.json", pr)
    res = load(f, "results.json", pr)
    if rd:
        rows = {r["layout"]: r for r in rd["rows"]}
        if rows.get("3,000 small files", {}).get("notes") != 3000:
            pr.append("read_small_files must return the 3,000 notes of the folder")
    if rd and res:
        p = prices(root)
        for name, r in res.items():
            want = r["gib"] * p["object_storage_per_gib_month"] + r["objects_read_per_night"] * 30 / 1000 * p["object_requests"]["get_per_1000"]
            if not near(r["monthly_sar"], want, 0.01):
                pr.append(f"the monthly cost of '{name}' does not follow from its size, its requests and the price sheet")
    filled(f, "explain.md", pr, 80)
    return pr


def check_1_4(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    runs = load(f, "runs.json", pr)
    res = load(f, "results.json", pr)
    if runs:
        modes = {(r["mode"], r["workers"]) for r in runs["runs"]}
        if ("serial", 1) not in modes:
            pr.append("runs.json has no serial run")
        for mode in ("threads", "processes"):
            if len([m for m in modes if m[0] == mode]) < 3:
                pr.append(f"runs.json needs {mode} with at least three worker counts")
    if runs and res:
        serial = next((r for r in runs["runs"] if r["mode"] == "serial"), None)
        for x in res["rows"]:
            if serial and not near(x["speed_up"], serial["wall_s"] / x["wall_s"], 0.02):
                pr.append(f"the speed-up of {x['mode']} x{x['workers']} is not the serial time divided by its time")
                break
            if not near(x["efficiency"], x["speed_up"] / x["workers"], 0.03):
                pr.append(f"the efficiency of {x['mode']} x{x['workers']} is not the speed-up divided by the workers")
                break
            if not x["same_answers"]:
                pr.append(f"{x['mode']} x{x['workers']} gave different categories from the serial run")
    filled(f, "explain.md", pr, 80)
    return pr
