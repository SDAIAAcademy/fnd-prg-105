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
        m = re.match(r"-\s*([\w (),/]+?)\s*:\s*(.*)$", line)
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


def near(a: float, b: float, rel: float = 0.02, slack: float = 0.0) -> bool:
    """Equal within a relative share, or within slack (the rounding of a printed value)."""
    return abs(a - b) <= max(rel * max(abs(a), abs(b), 1e-9), slack)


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
            if serial and not near(x["speed_up"], serial["wall_s"] / x["wall_s"], 0.02, 0.006):
                pr.append(f"the speed-up of {x['mode']} x{x['workers']} is not the serial time divided by its time")
                break
            if not near(x["efficiency"], x["speed_up"] / x["workers"], 0.03, 0.006):
                pr.append(f"the efficiency of {x['mode']} x{x['workers']} is not the speed-up divided by the workers")
                break
            if not x["same_answers"]:
                pr.append(f"{x['mode']} x{x['workers']} gave different categories from the serial run")
    filled(f, "explain.md", pr, 80)
    return pr


# ------------------------------------------------------------------ Day 2

def check_2_1(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    est = estimate(f, pr)
    res = load(f, "results.json", pr)
    cards = json.loads((root / "data" / "model_cards.json").read_text(encoding="utf-8"))
    if res:
        rows = res["rows"]
        for r in rows:
            if r["model"] in ("S", "M"):
                c = cards[r["model"]]
                d, v, ff = c["dim"], c["vocab"], c["ffn_hidden"]
                want = v * d + c["layers"] * (4 * d * d + 3 * d * ff + 2 * d) + d + (0 if c["tied_embeddings"] else v * d)
                if r["params"] != want:
                    pr.append(f"the parameter count of model {r['model']} does not follow the counting rule in count_params's docstring")
                    break
        bpp = {"fp32": 4, "fp16": 2, "int8": 1, "q4": 0.5}
        for r in rows:
            if not near(r["weights_mib"], r["params"] * bpp[r["format"]] / 2**20, 0.01):
                pr.append(f"weights_mib of {r['model']} at {r['format']} is not parameters x bytes per number in MiB")
                break
    if est.get("model_S_parameters", "?") not in ("", "?") and res:
        s = next(r for r in res["rows"] if r["model"] == "S")
        try:
            hand = int(float(est["model_S_parameters"].replace(",", "")))
            if hand != s["params"]:
                pr.append("your hand count of model S differs from the code's: find the step where they part (the check does not say which is right)")
        except ValueError:
            pr.append("estimate.md: model_S_parameters must be a number")
    filled(f, "sizing.md", pr, 60)
    return pr


def check_2_2(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    m = load(f, "measure.json", pr)
    res = load(f, "results.json", pr)
    if m:
        rows = {(r["label"], r["file"], r["way"]): r for r in m["rows"]}
        b = rows.get(("before", "S_fp16.npy", "loader"))
        a = rows.get(("after", "S_fp16.npy", "loader"))
        if not b or not a:
            pr.append("measure.json needs a before run and an after run that include S_fp16.npy")
        else:
            if a["added_mib"] > 1.3 * a["file_mib"]:
                pr.append("after the fix, loading S_fp16 still adds much more than the file size: look at what loader.py does after np.load")
            if a["dtype"] != "float16":
                pr.append("after the fix, the loader must keep the format the file was stored in")
    if res:
        p = prices(root)
        for label, r in res.items():
            if r["machine"] not in p["vm"] or p["vm"][r["machine"]]["memory_gib"] < r["needs_gib"]:
                pr.append(f"'{label}': the machine does not hold what it needs")
            elif not near(r["monthly_sar"], p["vm"][r["machine"]]["per_hour"] * 60, 0.01):
                pr.append(f"'{label}': the monthly cost is not 60 hours at the machine's rate")
    filled(f, "findings.md", pr, 80)
    return pr


def check_2_3(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    runs = load(f, "runs.json", pr)
    res = load(f, "results.json", pr)
    if runs:
        r = runs["runs"]
        asy = [k for k in r if k.startswith("async-")]
        if "seq" not in r or len(asy) < 2:
            pr.append("runs.json needs the sequential run and at least two asynchronous limits")
        for k, v in r.items():
            if v["ok"] != v["calls"]:
                pr.append(f"{k}: {v['calls'] - v['ok']} calls did not answer 200: is the mock API running with profile steady, and is .env there?")
        best = min((r[k]["wall_s"] for k in asy if k != "async-1"), default=None)
        if "seq" in r and best and best > r["seq"]["wall_s"] / 3:
            pr.append("no asynchronous run is clearly faster than the sequential one: are the calls really overlapping?")
    if runs and res:
        p = prices(root)
        for k, v in res.items():
            want = 6000 / 1000 * p["parts_api_per_1000_calls"] * 30
            if not near(v["api_sar"], want, 0.01):
                pr.append(f"{k}: the API cost is not the night's calls at the price sheet's rate for 30 nights")
                break
    filled(f, "findings.md", pr, 80)
    return pr


# salted hashes of the accepted limits of lab 2.4 (W4 accepts two answers)
LIMITS_2_4 = {"W1": {"567ec038df114683"}, "W2": {"c300f0d87382da8e"}, "W3": {"0dc0e1d765ba825d"},
              "W4": {"3b3b0b84b2172a93", "7b6c0d9aeb7bcae9"}}
RESOURCES = ("processor", "memory", "storage", "network")


def check_2_4(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    wl = load(f, "workloads.json", pr)
    lim = load(f, "limits.json", pr)
    if lim:
        right = 0
        for w, ok in LIMITS_2_4.items():
            e = lim.get(w, {})
            name = str(e.get("limit", "")).strip().lower()
            if name not in RESOURCES:
                pr.append(f"limits.json: {w} needs one of {', '.join(RESOURCES)}")
                continue
            if len(str(e.get("evidence", ""))) < 25 or not re.search(r"\d", str(e.get("evidence", ""))):
                pr.append(f"limits.json: the evidence for {w} needs a sentence with a number from workloads.json")
            right += h(w, name) in ok
        print(f"limits named as the reference names them: {right} of 4 (the outcome asks for three of four)")
        if right < 3:
            pr.append("fewer than three limits agree with the reference: read the busy cores, the memory and the per-item times again")
    res = load(f, "results.json", pr)
    if wl and res:
        rate = prices(root)["vm"]["s2"]["per_hour"]
        for w, c in res.items():
            if not near(c, 1000 * wl[w]["wall_s"] / 3600 * rate, 0.02, 0.00006):
                pr.append(f"the cost of {w} is not 1,000 runs at the s2 rate")
                break
    return pr


# ------------------------------------------------------------------ Day 3

def check_3_1(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    po = load(f, "ports.json", pr)
    ph = load(f, "phases.json", pr)
    nm = load(f, "names.json", pr)
    res = load(f, "results.json", pr)
    if po:
        states = [r["state"] for r in po["rows"]]
        if states[0] != "open":
            pr.append("the mock's own port is not open: is the mock running on the port you gave?")
        if len(states) < 2 or states[1] == "open":
            pr.append("the second port should be closed: try_port must tell an open port from a refused one")
    if ph:
        if ph.get("statuses") != [200]:
            pr.append("not every call answered 200: check .env and that the mock runs with profile steady")
        for c in ph["calls"][:3]:
            parts = c["lookup"] + c["connect"] + c["first_byte"] + c["rest"]
            if not near(parts, c["total"], 0.05):
                pr.append("the four phases of a call do not add up to its total: time each step from the end of the one before")
                break
    if nm and len(nm) != 3:
        pr.append("names.json should hold the three lookups")
    if ph and res:
        p = prices(root)
        if not near(res["machine_sar"], 1000 * ph["median_ms"]["total"] / 1000 / 3600 * p["vm"]["s1"]["per_hour"], 0.05):
            pr.append("the machine's cost of 1,000 calls does not follow from the median total and the s1 rate")
    filled(f, "findings.md", pr, 90)
    return pr


LABELS_3_2 = {
    "01-02": "495fbce53ca66eb6", "03-04": "23d181f44bf2f3da", "05-11": "069a7a9395b8121f",
    "12": "4eca871eaf511a44", "13-19": "644097b5eed9eec7", "20": "6d1323649debc967",
    "21-24": "3068db0b7da8e754", "26": "52ca12229909883c", "27-30": "d0816044dafd4c27",
    "32": "bb1c5cd0fe60c96a", "33": "2862e824c9ed8d89", "38": "8c844b6b6082932c",
    "39-41": "3fecc127ae385145", "43": "6014dae42343f899",
}


def check_3_2(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    an = load(f, "annotations.json", pr)
    if an:
        known = set(an.get("_labels", []))
        right, empty = 0, 0
        for item, ok in LABELS_3_2.items():
            e = an.get(item) or {}
            label = str(e.get("label", "")).strip().upper()
            if not label or label == "?":
                empty += 1
                continue
            if known and label not in known:
                pr.append(f"annotations.json: item {item} uses a label that is not in _labels")
            if len(str(e.get("note", "")).split()) < 2:
                pr.append(f"annotations.json: item {item} needs a note of a few words")
            right += h(item, label) == ok
        if empty:
            pr.append(f"annotations.json: {empty} items still have no label")
        print(f"groups labelled as the reference labels them: {right} of {len(LABELS_3_2)} (twelve or more passes)")
        if right < 12 and not empty:
            pr.append("fewer than twelve labels agree with the reference: read where each phase starts and ends again")
    filled(f, "answers.md", pr, 120)
    res = load(f, "results.json", pr)
    if res:
        p = prices(root)
        n = res.get("refusals", 0)
        if n != 30 * 400:
            pr.append("results.json: refusals should be 30 nights of 400")
        elif not near(res["api_sar"], n / 1000 * p["parts_api_per_1000_calls"]) or \
                not near(res["machine_sar"], n * 2 / 3600 * p["vm"]["s1"]["per_hour"]):
            pr.append("results.json: the costs do not follow from the price sheet (per 1,000 calls; s1 by the second)")
    return pr


def check_3_3(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    rf = load(f, "refresh.json", pr)
    log = lines(f, "retry_log.jsonl", pr)
    if rf:
        rows = rf["rows"]
        if any(r["status"] == 401 for r in rows):
            pr.append("some calls answered 401: copy .env.example to .env in the workspace")
        unfinished = [r for r in rows if r["status"] is None or r["status"] >= 500]
        if unfinished:
            pr.append(f"{len(unfinished)} parts still failed after the retries: retry 5xx answers, timeouts and dropped connections")
        if any(400 <= (r["status"] or 0) < 500 and r["attempts"] > 1 for r in rows):
            pr.append("a 4xx answer was retried: the same request gets the same answer")
        if log and len(log) != rf["calls"]:
            pr.append("retry_log.jsonl should hold one line per attempt")
    cl = f / "client.py"
    if cl.exists() and "liftlab_demo_key" in cl.read_text(encoding="utf-8"):
        pr.append("client.py still holds the key: read it from the environment with api_key()")
    if log:
        text = (f / "retry_log.jsonl").read_text(encoding="utf-8")
        if "liftlab_demo_key" in text or "Bearer" in text:
            pr.append("retry_log.jsonl holds the key: log the outcome, never the headers")
        if any(e.get("outcome") == "timeout" and e.get("ms", 0) > 1500 for e in log):
            pr.append("a timed-out attempt took more than 1.5 s: give every call a timeout of 1 s")
        waits: dict[int, set] = {}
        for e in log:
            cap = min(2.0, 0.2 * 2 ** (e.get("attempt", 1) - 1))
            if e.get("wait_s", 0) > cap + 1e-6:
                pr.append(f"a wait after attempt {e.get('attempt')} is longer than min(2.0, 0.2 x 2^(attempt-1))")
                break
            if e.get("wait_s", 0) > 0:
                waits.setdefault(e["attempt"], set()).add(e["wait_s"])
        if not waits:
            pr.append("no attempt waited before the next one: sleep backoff_s between attempts")
        elif all(len(v) == 1 for v in waits.values()) and sum(map(len, waits.values())) < len([e for e in log if e.get("wait_s")]):
            pr.append("every wait after the same attempt is the same: draw the wait at random (full jitter)")
    res = load(f, "results.json", pr)
    if rf and res:
        p = prices(root)
        calls = rf["calls"] / rf["parts"] * 12_000
        if not near(res["api_sar"], 30 * calls / 1000 * p["parts_api_per_1000_calls"], 0.01) or \
                not near(res["machine_sar"], 30 * rf["wall_s"] / rf["parts"] * 12_000 / 3600 * p["vm"]["s1"]["per_hour"], 0.01):
            pr.append("results.json: the costs do not follow from refresh.json and the price sheet")
    filled(f, "findings.md", pr, 110)
    return pr


def check_3_4(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    burst = load(f, "burst.json", pr)
    paced = load(f, "paced.json", pr)
    log = lines(f, "paced_log.jsonl", pr)
    if paced:
        if paced.get("workers") != 4 or paced.get("rate", 99) > 5:
            pr.append("paced.json: run it as given, 4 threads at 4.5 calls a second")
        if paced["share_429"] >= 0.02:
            pr.append(f"paced.json: {paced['share_429']:.1%} of the calls were refused with 429 (under 2% passes): "
                      "is the Pacer shared by all threads, with a capacity of 1?")
        if paced["not_priced"]:
            pr.append(f"paced.json: {len(paced['not_priced'])} parts were left without a price")
        if paced["wall_s"] > paced["deadline_s"]:
            pr.append(f"paced.json: the night took {paced['wall_s']:.0f} s, past the deadline of {paced['deadline_s']} s")
        if burst and paced["share_429"] >= burst["share_429"]:
            pr.append("the paced night was refused as often as the burst: is pace=pacer.wait reaching the client?")
    for e in log:
        if e.get("outcome") == "429" and e.get("header") is not None and e.get("wait_s", 0) + 1e-6 < float(e["header"]):
            pr.append("after a 429 the client waited less than Retry-After asked: retry_after_s must return the header's seconds")
            break
    res = load(f, "results.json", pr)
    if res and burst and paced:
        p = prices(root)["parts_api_per_1000_calls"]
        for name, run in (("burst", burst), ("paced", paced)):
            r, scale = res.get(name, {}), 12_000 / run["parts"]
            if not r or not near(r["api_sar"], 30 * run["calls"] * scale / 1000 * p, 0.01) or \
                    not near(r["wasted_sar"], 30 * run["calls_429"] * scale / 1000 * p, 0.01):
                pr.append(f"results.json: the {name} costs do not follow from {name}.json and the price sheet")
    filled(f, "findings.md", pr, 110)
    return pr


# ------------------------------------------------------------------ Day 4

def _tenancy(root: Path) -> dict:
    p = root / ".liftcloud" / "state.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"resources": {}, "objects": {}}


def _teardown(f: Path, pr: list[str]) -> dict | None:
    td = load(f, "teardown.json", pr)
    if td is not None and td.get("remaining"):
        names = ", ".join(r["name"] for r in td["remaining"])
        pr.append(f"teardown.json: still running or stored: {names}; tear everything down and write the record again")
    return td


def _run(f: Path, pr: list[str], name: str = "run_log.jsonl") -> tuple[dict | None, dict | None]:
    log = lines(f, name, pr)
    starts = [e for e in log if e.get("event") == "run_start"]
    ends = [e for e in log if e.get("event") == "run_end"]
    return (starts[-1] if starts else None), (ends[-1] if ends else None)


def _region_rate(root: Path, size: str, region: str = "A") -> float:
    p = prices(root)
    return p["vm"][size]["per_hour"] * p["region_factor"][region]


def check_4_1(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    cf = f / "job" / "Containerfile"
    if not cf.exists():
        pr.append("job/Containerfile is missing")
    else:
        rows = [x.strip() for x in cf.read_text(encoding="utf-8").splitlines() if x.strip() and not x.strip().startswith("#")]
        frm = next((x for x in rows if x.upper().startswith("FROM ")), "")
        if ":" not in frm or frm.endswith(":latest"):
            pr.append("Containerfile: name the base image with a version tag, not latest and not bare")
        users = [x.split(None, 1)[1].strip() if " " in x else "" for x in rows if x.upper().startswith("USER")]
        if not users or users[-1] in ("root", "0", "0:0"):
            pr.append("Containerfile: the TODO for an ordinary user is still open (a USER line that is not root)")
        cmds = [x for x in rows if x.upper().startswith("CMD")]
        if not cmds or not re.match(r"CMD\s*\[", cmds[-1], re.I):
            pr.append("Containerfile: the command is not in exec form (CMD [\"python\", ...])")
        if any(re.search(r"\.env\b", x) for x in rows if x.upper().startswith(("COPY", "ADD"))):
            pr.append("Containerfile: it copies the .env file into the image")
    ig = f / "job" / ".containerignore"
    if not ig.exists():
        pr.append("job/.containerignore is missing: the image takes everything in the folder")
    st = _tenancy(root)
    start, end = _run(f, pr)
    if start:
        img = next((r for r in st["resources"].values() if r["kind"] == "image" and r.get("digest") == start.get("digest")), None)
        if not start.get("digest") or not img:
            pr.append("run_log.jsonl: the run did not start from a pushed image (vm run --image tagger:1)")
        else:
            bad = [x["path"] for x in img.get("files", []) if x["path"].endswith(".env") or x["path"].startswith("data/") or x["path"].endswith(".jsonl")]
            if bad:
                pr.append(f"the image the machine ran still holds {len(bad)} file(s) that must not be in an image: push again after the ignore file")
    if end and end.get("exit_code") != 0:
        pr.append(f"the run ended with exit code {end.get('exit_code')}: read the run log")
    _teardown(f, pr)
    res = load(f, "results.json", pr)
    if res and start and end:
        p = prices(root)
        for i in res.get("images", []):
            if not near(i["month_sar"], i["mib"] / 1024 * p["registry_per_gib_month"]):
                pr.append("results.json: a month in the registry does not follow from the image's MiB and the price sheet")
                break
        if not near(res["run_sar"], max(end["seconds"], p["vm_minimum_seconds"]) / 3600 * _region_rate(root, start["size"], start.get("region", "A"))):
            pr.append("results.json: the run's cost does not follow from its seconds, the minimum and the size's rate")
    filled(f, "findings.md", pr, 70)
    return pr


LEVELS = ("public", "restricted", "secret", "top-secret")


def _names_a_building(path: Path) -> bool:
    """True when any record of the dataset carries a building code (rule 2 of RULE.md)."""
    t = path.read_text(encoding="utf-8")
    return bool(re.search(r'"building"\s*:', t))


def check_4_2(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    placed = load(f, "placed.json", pr)
    if placed:
        names = {r["dataset"] for r in placed}
        for ds in ("restricted_extract.jsonl", "tagged_sample.jsonl", "counts_by_category.json"):
            if ds not in names:
                pr.append(f"placed.json: {ds} is not in the plan")
        for r in placed:
            if r["status"] != "placed":
                pr.append(f"placed.json: {r['dataset']} was refused: change plan.json and run place.py again")
            if r["class"] not in LEVELS:
                pr.append(f"placed.json: {r['dataset']} has a class that is not one of {', '.join(LEVELS)}")
            ds = f / "datasets" / r["dataset"]
            if ds.exists() and r["class"] == "public" and _names_a_building(ds):
                pr.append(f"{r['dataset']} names buildings, so RULE.md does not let it be public")
            if r["dataset"] == "restricted_extract.jsonl" and r["class"] != "restricted":
                pr.append("the restricted extract must keep its class")
            if r["class"] == "restricted" and (r["region"] != "A" or r["public"]):
                pr.append(f"{r['dataset']} is restricted yet placed in Region {r['region']}{' and public' if r['public'] else ''}")
    rec = filled(f, "placement.md", pr, 90)
    if rec:
        for ds in ("restricted_extract", "tagged_sample", "counts_by_category"):
            part = rec.split(ds, 1)[1].split("##", 1)[0] if ds in rec else ""
            if len(part.split()) < 15:
                pr.append(f"placement.md: the section on {ds} needs the class, the region and the reason (15 words or more)")
        if not re.search(r"data protection officer", rec, re.I):
            pr.append("placement.md: name the role that approves each placement")
    _teardown(f, pr)
    res = load(f, "results.json", pr)
    if res and placed:
        p = prices(root)
        for r in placed:
            if r["status"] == "placed":
                want = r["bytes"] / 2**30 * p["object_storage_per_gib_month"] * p["region_factor"][r["region"]] + p["object_requests"]["put_per_1000"] / 1000
                if not near(res.get(r["dataset"], -1), want):
                    pr.append(f"results.json: the month for {r['dataset']} does not follow from its bytes, its region and the price sheet")
    return pr


def _policy_tests(f: Path, pr: list[str]) -> None:
    """The given deny tests, run against policy.json with the tenancy's own decision rule."""
    import importlib.util

    pol = load(f, "policy.json", pr)
    tests = load(f, "tests.json", pr)
    if not pol or tests is None:
        return
    spec = importlib.util.find_spec("liftlab.cloud")
    if spec is None:
        pr.append("liftlab is not importable: run uv sync in the workspace")
        return
    from liftlab.cloud import decide

    tests = [t for t in tests if "action" in t]
    if not any(t["expect"] == "allow" for t in tests):
        pr.append("tests.json: add one test with expect allow for each action the job needs")
    for t in tests:
        if decide(pol, t["action"], t["resource"]) != t["expect"]:
            pr.append(f"policy.json: {t['action']} on {t['resource']} should be {t['expect']}")
    for s in pol.get("statements", []):
        if s.get("effect") == "allow":
            if any(a in ("*", "object:*") for a in s.get("actions", [])):
                pr.append("policy.json: an allow with a wildcard action grants actions the job never takes")
            if any(r in ("*", "lift-notes-a/*") for r in s.get("resources", [])):
                pr.append("policy.json: an allow on a whole bucket or on everything is wider than the job needs")


def check_4_3(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    _policy_tests(f, pr)
    log = lines(f, "run_log.jsonl", pr)
    ends = [e for e in log if e.get("event") == "run_end"]
    if log and not any(e.get("event") == "access" and e.get("decision") == "deny" for e in log):
        pr.append("run_log.jsonl: no denial yet: run the job with the minimal role before you change the job")
    if ends and ends[-1].get("exit_code") != 0:
        pr.append("the last run did not finish: read the denial in run_log.jsonl, fix what needs fixing and run again")
    if any(e.get("event") == "access" and e.get("action") == "object:delete" and e.get("decision") == "allow" for e in log):
        pr.append("run_log.jsonl: the job was allowed to delete objects")
    _teardown(f, pr)
    res = load(f, "results.json", pr)
    if res:
        p = prices(root)
        starts = [e for e in log if e.get("event") == "run_start"]
        want = sum(max(e["seconds"], p["vm_minimum_seconds"]) / 3600 * _region_rate(root, s["size"]) for s, e in zip(starts, ends))
        if not near(res.get("runs_sar", -1), want):
            pr.append("results.json: the runs' cost does not follow from their seconds, the minimum and the s2 rate")
    filled(f, "findings.md", pr, 110)
    return pr


def check_4_4(f: Path, root: Path) -> list[str]:
    pr: list[str] = []
    estimate(f, pr)
    p = prices(root)
    left = load(f, "leftovers.json", pr)
    if left is not None:
        want = {"old-batch-vm": p["hours_per_month"] * p["vm"]["s4"]["per_hour"] * p["region_factor"]["B"],
                "scratch-disk": 200 * p["block_disk_per_gib_month"], "tmp-export": 0.0}
        for name, month in want.items():
            e = left.get(name)
            if not e:
                pr.append(f"leftovers.json: no entry for {name} (see 'uv run liftcloud inventory')")
                continue
            if len(str(e.get("why", "")).split()) < 6 or len(str(e.get("decision", "")).split()) < 4:
                pr.append(f"leftovers.json: {name} needs why it is idle or a risk, and a decision with the role that takes it")
            if abs(float(e.get("per_month_if_left_sar", -1)) - month) > max(0.02 * month, 0.01):
                pr.append(f"leftovers.json: the monthly cost of {name} does not match the inventory")
    g = f / "guard.py"
    if g.exists():
        import importlib.util

        spec = importlib.util.spec_from_file_location("guard_under_check", g)
        mod = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(mod)
            cases = [((0.10, 3.00, 5.00), True), ((1.10, 3.00, 5.00), False), ((1.00, 3.00, 5.00), True), ((0.01, 4.20, 5.00), False)]
            if any(bool(mod.allowed(*args)) != ok for args, ok in cases):
                pr.append("guard.py: allowed() does not keep spent plus the estimate within 80% of the cap")
        except NotImplementedError:
            pr.append("guard.py: allowed() is not written yet")
    night = load(f, "night.json", pr)
    if night:
        if night.get("decision") != "run" or night.get("exit_code") != 0:
            pr.append("night.json: the night did not run to the end under the guard: run run_night.py with the tenancy's own cap")
    _teardown(f, pr)
    res = load(f, "results.json", pr)
    td = load(f, "teardown.json", [])
    if res and td and not near(res.get("meter_total_sar", -1), td["total_cost_sar"]):
        pr.append("results.json: meter_total_sar is not the teardown record's total")
    if res and left is not None and not near(res.get("leftovers_month_sar", -1), sum(v.get("per_month_if_left_sar", 0) for k, v in left.items() if not k.startswith("_")), 0.01):
        pr.append("results.json: leftovers_month_sar is not the sum of leftovers.json")
    return pr
