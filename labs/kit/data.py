"""The synthetic data of the lift maintenance company, written by the workspace setup.

Python standard library only, seed 105: the same bytes on every run. Everything is invented.
Buildings are codes (B-0001), technicians are coded roles (TC-01), access codes are two letters
and two digits (AC-QK72) that open nothing, and the two cloud regions are Region A (in the
Kingdom) and Region B (outside it). No person, place, product or provider is named.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

SEED = 105

FAULTS = {
    "DOOR": ["door reopens twice before closing", "door operator belt worn and slipping",
             "door sensor dirty, door stays open", "landing door lock misaligned on floor {f}",
             "car door slow to close after rain", "door gibs worn on landing {f}"],
    "LEVELLING": ["car stops about 3 cm above floor level at {f}", "levelling error at landing {f}",
                  "car stops below floor {f} with a step", "car relevelling repeatedly at {f}",
                  "floor position sensor drift reported", "step at landing sill on floor {f}"],
    "NOISE": ["noise from machine room during start", "rope squeal in shaft near floor {f}",
              "guide shoe scraping on travel up", "vibration in car during travel",
              "rattle from car panels reported by caretaker", "humming from motor when idle"],
    "CONTROLLER": ["controller fault code logged twice", "controller reset required after lockup",
                   "call buttons not registering on floor {f}", "display shows wrong floor",
                   "controller board replaced under contract", "car ignores hall calls from {f}"],
    "POWER": ["power supply tripped overnight", "lift out of service after power cut",
              "fuse replaced in lift panel", "battery of emergency lowering flat",
              "voltage drop at start, contactor chatter", "main switch found off on arrival"],
    "SAFETY": ["alarm button not working in car", "emergency light failed in car",
               "overspeed governor test due and done", "car phone line silent on test",
               "safety gear inspection completed", "pit stop switch faulty, replaced"],
}
ACTIONS = ["adjusted and tested 20 cycles", "cleaned and tested", "replaced part from van stock",
           "ordered part, lift left in service", "ordered part, lift taken out of service",
           "reset and monitored for 15 minutes", "logged for the next planned visit",
           "explained to the caretaker, no fault found"]
EXTRAS = ["", "", "", "Caretaker present.", "Second visit this month.", "Photos taken.",
          "Customer asked for a quote.", "Shaft light weak.", "Machine room clean."]
CODE_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
LETTERS = CODE_CHARS[:24]
DIGITS = CODE_CHARS[24:]


def access_code(rng: random.Random) -> str:
    # two letters, then two digits: never a number, never a word or a name. The draws are the
    # same as before (four characters, redrawn while all are digits), so the rest of the data
    # does not move; each drawn character is then mapped to a letter or a digit by its place.
    while True:
        c = [rng.choice(CODE_CHARS) for _ in range(4)]
        if any(ch.isalpha() for ch in c):
            break
    letters = [LETTERS[CODE_CHARS.index(ch) % len(LETTERS)] for ch in c[:2]]
    digits = [DIGITS[CODE_CHARS.index(ch) % len(DIGITS)] for ch in c[2:]]
    return "AC-" + "".join(letters + digits)


def make_notes(rng: random.Random, n: int, start: int = 1, code_rate: float = 0.12) -> list[dict]:
    notes = []
    cats = list(FAULTS)
    for i in range(start, start + n):
        cat = rng.choices(cats, weights=[30, 18, 16, 16, 12, 8])[0]
        phrase = rng.choice(FAULTS[cat]).format(f=rng.randint(1, 18))
        text = f"{phrase[0].upper()}{phrase[1:]}; {rng.choice(ACTIONS)}."
        extra = rng.choice(EXTRAS)
        if extra:
            text += f" {extra}"
        if rng.random() < code_rate:
            text += f" Entered by the service door, code {access_code(rng)}."
        month = rng.randint(1, 6)
        notes.append({
            "note_id": f"N-{i:06d}",
            "building": f"B-{rng.randint(1, 420):04d}",
            "lift": f"L{rng.randint(1, 6)}",
            "technician": f"TC-{rng.randint(1, 36):02d}",
            "visit_date": f"2026-{month:02d}-{rng.randint(1, 28):02d}",
            "text": text,
            "true_category": cat,
        })
    return notes


PRICE_SHEET = {
    "_note": "The course's own training price sheet: illustrative numbers in Saudi riyals (SAR), not the price list of any provider. Use your tenancy's prices when you have them.",
    "currency": "SAR",
    "vm_minimum_seconds": 60,
    "vm": {
        "s1": {"vcpu": 1, "memory_gib": 2, "per_hour": 0.10, "region": ["A", "B"]},
        "s2": {"vcpu": 2, "memory_gib": 4, "per_hour": 0.20, "region": ["A", "B"]},
        "s4": {"vcpu": 4, "memory_gib": 8, "per_hour": 0.40, "region": ["A", "B"]},
        "s8": {"vcpu": 8, "memory_gib": 16, "per_hour": 0.80, "region": ["A", "B"]},
        "m4": {"vcpu": 4, "memory_gib": 32, "per_hour": 0.70, "region": ["A", "B"]},
        "g1": {"vcpu": 8, "memory_gib": 32, "accelerators": 1, "accelerator_memory_gib": 16, "per_hour": 4.00, "region": ["A"]},
    },
    "region_factor": {"A": 1.0, "B": 0.85},
    "object_storage_per_gib_month": 0.09,
    "object_requests": {"put_per_1000": 0.02, "get_per_1000": 0.004},
    "block_disk_per_gib_month": 0.15,
    "registry_per_gib_month": 0.40,
    "transfer_out_of_region_per_gib": 0.35,
    "parts_api_per_1000_calls": 0.05,
    "hosted_model_tokens": {"input_per_1000": 0.002, "output_per_1000": 0.006},
    "hours_per_month": 730,
}

MODEL_CARDS = {
    "_note": "Two synthetic model shapes for lab 2.1 and 2.2. The weights are random numbers the lab writes on your disk: nothing is downloaded.",
    "S": {"vocab": 8000, "dim": 288, "layers": 6, "ffn_hidden": 768, "tied_embeddings": False},
    "M": {"vocab": 8000, "dim": 512, "layers": 8, "ffn_hidden": 1376, "tied_embeddings": False},
    "X": {"params_billion": 3.0, "_note": "the size the operations lead asked about: a parameter count only, for the fit and price steps"},
}

WORKLOADS = [
    {"id": "W1", "title": "Tag 60,000 visit notes", "runs": "the tagging job, serial, notes already in memory"},
    {"id": "W2", "title": "Look up 4 million random building records", "runs": "random reads from a 512 MiB table held in memory"},
    {"id": "W3", "title": "Read last month's notes from 3,000 small files", "runs": "open and read 3,000 small files, each under 1 KiB"},
    {"id": "W4", "title": "Load model M's weights at fp32", "runs": "read the 134 MB weight file of lab 2.2 into memory"},
]

PARTS = [f"P-{p}-{i:04d}" for p in ("DR", "LV", "CT", "PW", "SF") for i in range(1, 81)]

TRACE = """\
The lift maintenance company · captured trace of one call to the parts price API (synthetic)
Captured with a command-line client in verbose mode; addresses are documentation addresses.

01  * Host parts-api.lift.test:443 was resolved.
02  * IPv4: 203.0.113.24
03  *   Trying 203.0.113.24:443...
04  * Connected to parts-api.lift.test (203.0.113.24) port 443
05  * ALPN: curl offers http/1.1
06  * TLSv1.3 (OUT), TLS handshake, Client hello (1):
07  * TLSv1.3 (IN), TLS handshake, Server hello (2):
08  * TLSv1.3 (IN), TLS handshake, Certificate (11):
09  * TLSv1.3 (IN), TLS handshake, CERT verify (15):
10  * TLSv1.3 (IN), TLS handshake, Finished (20):
11  * TLSv1.3 (OUT), TLS handshake, Finished (20):
12  * SSL connection using TLSv1.3 / TLS_AES_128_GCM_SHA256
13  * Server certificate:
14  *  subject: CN=parts-api.lift.test
15  *  start date: Sep  1 00:00:00 2026 GMT
16  *  expire date: Nov 30 23:59:59 2026 GMT
17  *  subjectAltName: host "parts-api.lift.test" matched cert's "parts-api.lift.test"
18  *  issuer: CN=Lift Training Issuing CA
19  *  SSL certificate verify ok.
20  > GET /v1/parts/P-DR-0042/price HTTP/1.1
21  > Host: parts-api.lift.test
22  > Authorization: Bearer liftlab_demo_[hidden]
23  > Accept: application/json
24  > User-Agent: lift-tagger/1.0
25  >
26  < HTTP/1.1 429 Too Many Requests
27  < Content-Type: application/json
28  < Retry-After: 2
29  < X-RateLimit-Limit: 5
30  < X-RateLimit-Remaining: 0
31  <
32  {"error": "rate_limited", "detail": "5 requests per second"}
33  * Waiting 2 seconds as the server asked
34  > GET /v1/parts/P-DR-0042/price HTTP/1.1
35  > Host: parts-api.lift.test
36  > Authorization: Bearer liftlab_demo_[hidden]
37  >
38  < HTTP/1.1 200 OK
39  < Content-Type: application/json
40  < Cache-Control: max-age=300
41  < Content-Length: 61
42  <
43  {"part": "P-DR-0042", "price_sar": 184.50, "in_stock": true}
44  * Connection #0 to host parts-api.lift.test left intact
"""

# the phases of the trace a participant labels in lab 3.2, and the line ranges to label
TRACE_ITEMS = ["01-02", "03-04", "05-11", "12", "13-19", "20", "21-24", "26", "27-30", "32", "33", "38", "39-41", "43"]


def write_all(out: Path, large: bool = True) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    notes = make_notes(rng, 60000 if large else 6000)
    with (out / "notes.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for n in notes:
            f.write(json.dumps(n, ensure_ascii=False) + "\n")
    restricted = [n for n in notes[:6000] if "code AC-" in n["text"]]
    with (out / "restricted_extract.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for n in restricted:
            f.write(json.dumps({k: n[k] for k in ("note_id", "building", "visit_date", "text")}, ensure_ascii=False) + "\n")
    crng = random.Random(SEED + 1)
    cap = make_notes(crng, 1200, start=900001, code_rate=0.0)
    with (out / "notes_capstone.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for n in cap:
            f.write(json.dumps({k: n[k] for k in ("note_id", "building", "text")}, ensure_ascii=False) + "\n")
    for name, obj in (("price_sheet.json", PRICE_SHEET), ("model_cards.json", MODEL_CARDS),
                      ("workloads.json", WORKLOADS), ("parts.json", PARTS)):
        (out / name).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    (out / "trace_3_2.txt").write_text(TRACE, encoding="utf-8", newline="\n")
    (out / "trace_items.json").write_text(json.dumps(TRACE_ITEMS) + "\n", encoding="utf-8", newline="\n")
    return {"notes": len(notes), "restricted": len(restricted), "capstone_notes": len(cap)}


if __name__ == "__main__":
    import sys

    print(write_all(Path(sys.argv[1] if len(sys.argv) > 1 else "data")))
