"""The numbers the slides quote that do not come from a lab: parallel examples on other jobs of
the company, so that no slide gives away a lab's answer. Run from inside the lab workspace:

    uv run python <course>/labs/_tools/slide_examples.py day1

Every timing depends on the machine; the slides say which machine and that yours will differ.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import random
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def quote_letters(n: int) -> list[str]:
    """The finance team's job: one quote letter per open repair, formatted and fingerprinted."""
    rng = random.Random(7)
    out = []
    for i in range(n):
        lines = [f"Quote Q-{i:06d} for building B-{rng.randint(1, 420):04d}"]
        for j in range(rng.randint(2, 6)):
            lines.append(f"  part P-CT-{rng.randint(1, 80):04d} x{rng.randint(1, 4)} at {rng.uniform(40, 440):.2f} SAR")
        text = "\n".join(lines)
        for _ in range(40):
            text = hashlib.sha256(text.encode()).hexdigest() + text[64:]
        out.append(text)
    return out


def day1() -> None:
    import numpy as np
    from liftlab.monitor import Monitor
    from liftlab.common import vm_cost

    with Monitor() as m:
        letters = quote_letters(20000)
    print("session 1 quote letters", len(letters), m.summary)
    print("session 1 cost of 90 s on s4:", vm_cost("s4", 90), "on s1 for 40 s:", vm_cost("s1", 40), "on s1 for 400 s:", vm_cost("s1", 400))

    a = np.random.default_rng(1).random((4096, 4096))
    def t(fn, reps=5):
        best = 1e9
        for _ in range(reps):
            s = time.perf_counter(); fn(); best = min(best, time.perf_counter() - s)
        return best
    rows = t(lambda: sum(float(a[i, :].sum()) for i in range(4096)))
    cols = t(lambda: sum(float(a[:, j].sum()) for j in range(4096)))
    print(f"session 2 4096x4096 float64 (128 MiB): by rows {rows:.3f} s, by columns {cols:.3f} s, ratio {cols / rows:.1f}")

    tmp = Path("slide-examples-tmp")
    tmp.mkdir(exist_ok=True)
    try:
        rng = random.Random(3)
        prices = [{"part": f"P-PW-{i:04d}", "price_sar": round(rng.uniform(40, 440), 2), "supplier": f"Vendor {'ABC'[i % 3]}"} for i in range(2000)]
        s = time.perf_counter()
        for p in prices:
            (tmp / f"{p['part']}.json").write_text(json.dumps(p), encoding="utf-8")
        many = time.perf_counter() - s
        s = time.perf_counter()
        (tmp / "all.jsonl").write_text("".join(json.dumps(p) + "\n" for p in prices), encoding="utf-8")
        one = time.perf_counter() - s
        raw = (tmp / "all.jsonl").read_bytes()
        gz = gzip.compress(raw, 6)
        print(f"session 3 write 2,000 price records: 2,000 files {many:.3f} s, one file {one:.4f} s, ratio {many / one:.0f}; "
              f"{len(raw) / 1024:.0f} KiB plain, {len(gz) / 1024:.0f} KiB gzip ({100 * len(gz) / len(raw):.0f}%)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    bufs = [random.Random(i).randbytes(32 * 2**20) for i in range(8)]
    def hash_all(workers):
        s = time.perf_counter()
        with ThreadPoolExecutor(workers) as ex:
            list(ex.map(lambda b: hashlib.sha256(b).hexdigest(), bufs))
        return time.perf_counter() - s
    h1, h4 = hash_all(1), hash_all(4)
    def py_work(_):
        x = 0
        for i in range(3_000_000):
            x += i * i % 7
        return x
    def py_all(workers):
        s = time.perf_counter()
        with ThreadPoolExecutor(workers) as ex:
            list(ex.map(py_work, range(8)))
        return time.perf_counter() - s
    p1, p4 = py_all(1), py_all(4)
    print(f"session 4 threads: hashing 8 x 32 MiB 1 thread {h1:.2f} s, 4 threads {h4:.2f} s (x{h1 / h4:.1f}); "
          f"pure Python loop 1 thread {p1:.2f} s, 4 threads {p4:.2f} s (x{p1 / p4:.1f})")


def day2() -> None:
    import asyncio
    import numpy as np
    import psutil

    card = {"vocab": 4000, "dim": 256, "layers": 4, "ffn_hidden": 688}
    d, v, f = card["dim"], card["vocab"], card["ffn_hidden"]
    per_layer = 4 * d * d + 3 * d * f + 2 * d
    total = v * d + card["layers"] * per_layer + d + v * d
    print(f"session 1 model P: embedding {v * d:,}, per layer {per_layer:,}, total {total:,}, "
          f"fp32 {total * 4 / 2**20:.2f} MiB, fp16 {total * 2 / 2**20:.2f} MiB, int8 {total / 2**20:.2f} MiB")

    proc = psutil.Process()
    path = Path("slide-examples-prices.npy")
    np.save(path, np.random.default_rng(5).random((2000, 20000)))
    r0 = proc.memory_info().rss
    m = np.load(path, mmap_mode="r")
    r1 = proc.memory_info().rss
    a = np.load(path)
    r2 = proc.memory_info().rss
    b = a.astype(np.float32)
    r3 = proc.memory_info().rss
    print(f"session 2 price matrix file {path.stat().st_size / 2**20:.0f} MiB: memory map adds {(r1 - r0) / 2**20:.1f} MiB, "
          f"load adds {(r2 - r1) / 2**20:.0f} MiB, astype(float32) adds {(r3 - r2) / 2**20:.0f} MiB more")
    del m, a, b
    path.unlink()

    async def lookup(i):
        await asyncio.sleep(0.1)
        return i

    async def all_at_once():
        return await asyncio.gather(*(lookup(i) for i in range(100)))

    s = time.perf_counter()
    for i in range(100):
        time.sleep(0.1)
    seq = time.perf_counter() - s
    s = time.perf_counter()
    asyncio.run(all_at_once())
    conc = time.perf_counter() - s
    print(f"session 3 100 waits of 0.1 s: one after another {seq:.2f} s, with asyncio.gather {conc:.2f} s")


def day3() -> None:
    """Parallel examples for Day 3: a tiny local status service (not the parts API), a herd of
    clients retrying, and a token bucket at a rate the labs do not use."""
    import http.client
    import socket
    import statistics
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    class Status(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def do_GET(self):
            time.sleep(0.02)  # the alarm status service thinks for 20 ms
            body = b'{"alarm": "clear"}'
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    srv = ThreadingHTTPServer(("127.0.0.1", 0), Status)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    rows = []
    for _ in range(20):
        t0 = time.perf_counter()
        info = socket.getaddrinfo("localhost", port, socket.AF_INET, socket.SOCK_STREAM)
        t1 = time.perf_counter()
        sock = socket.create_connection(info[0][4][:2])
        t2 = time.perf_counter()
        sock.sendall(b"GET /alarms/B-0001 HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
        sock.recv(1)
        t3 = time.perf_counter()
        while sock.recv(4096):
            pass
        t4 = time.perf_counter()
        sock.close()
        rows.append([t1 - t0, t2 - t1, t3 - t2, t4 - t3])
    med = [statistics.median(r[i] for r in rows) * 1000 for i in range(4)]
    print("session 1 alarm status service, 20 ms of work, medians of 20 calls (ms): "
          f"lookup {med[0]:.1f}, connect {med[1]:.1f}, first byte {med[2]:.1f}, rest {med[3]:.1f}, total {sum(med):.1f}")
    srv.shutdown()
    srv.server_close()

    # session 3: 500 clients fail at the same moment and retry; how many arrive in the busiest 50 ms?
    rng = random.Random(3)
    def busiest(times):
        times = sorted(times)
        j, best = 0, 0
        for i, t in enumerate(times):
            while times[i] - times[j] > 0.05:
                j += 1
            best = max(best, i - j + 1)
        return best
    fixed = [1.0 for _ in range(500)]
    jitter = [rng.uniform(0, 1.0) for _ in range(500)]
    print(f"session 3 500 clients retrying after a fixed 1 s: {busiest(fixed)} calls in the busiest 50 ms; "
          f"with full jitter up to 1 s: {busiest(jitter)}")
    sched = [min(8.0, 0.5 * 2 ** (a - 1)) for a in range(1, 6)]
    print(f"session 3 back-off bound, base 0.5 s, cap 8 s, attempts 1-5: {sched}")

    # session 4: a token bucket of 3 a second, capacity 1 against capacity 3, first two seconds
    def bucket(rate, cap, n=12):
        tokens, last, t, sent = cap, 0.0, 0.0, []
        while len(sent) < n:
            tokens = min(cap, tokens + (t - last) * rate)
            last = t
            if tokens >= 1 - 1e-9:
                tokens -= 1
                sent.append(round(t, 3))
            else:
                t += (1 - tokens) / rate
        return sent
    for cap in (1, 3):
        s_ = bucket(3, cap)
        print(f"session 4 bucket 3/s capacity {cap}: calls in the first second {sum(x < 1 for x in s_)}, "
              f"first send times {s_[:5]}")



def day4() -> None:
    """Parallel examples for Day 4: the inspection-photo archive and the quote job, priced on the
    course's training price sheet. No container engine and no tenancy needed."""
    from liftlab.cloud import decide
    from liftlab.common import prices

    p = prices()
    # session 1: a digest is a hash of the bytes; a tag is a name that can be moved
    a, b = b"quote job, build 1", b"quote job, build 1 "
    print("session 1 digests of two contexts one space apart:",
          hashlib.sha256(a).hexdigest()[:12], hashlib.sha256(b).hexdigest()[:12])
    for mib in (50, 500, 2048):
        print(f"session 1 an image of {mib} MiB for a month in the registry: {mib / 1024 * p['registry_per_gib_month']:.4f} SAR")
    # session 2: the inspection-photo archive, 40 GiB, in each region, and a monthly copy out
    gib = 40
    for r in ("A", "B"):
        print(f"session 2 {gib} GiB of photos for a month in Region {r}: "
              f"{gib * p['object_storage_per_gib_month'] * p['region_factor'][r]:.2f} SAR")
    print(f"session 2 copying the {gib} GiB out of the region once: {gib * p['transfer_out_of_region_per_gib']:.2f} SAR")
    # session 3: the quote job's role, evaluated
    pol = {"statements": [
        {"effect": "allow", "actions": ["object:get", "object:list"], "resources": ["quotes-a/open/*"]},
        {"effect": "allow", "actions": ["object:put"], "resources": ["quotes-a/letters/*"]},
        {"effect": "deny", "actions": ["object:delete"], "resources": ["quotes-a/*"]}]}
    for act, res in (("object:get", "quotes-a/open/Q-000102.json"), ("object:put", "quotes-a/open/Q-000102.json"),
                     ("object:put", "quotes-a/letters/Q-000102.txt"), ("object:delete", "quotes-a/letters/Q-000102.txt"),
                     ("object:get", "lift-notes-a/notes/part-000.jsonl")):
        print(f"session 3 {act:<14} {res:<34} {decide(pol, act, res)}")
    # session 4: pricing units and an accelerator machine forgotten over a weekend
    g1 = p["vm"]["g1"]["per_hour"]
    print(f"session 4 g1 left from a Thursday evening run to Sunday morning, 60 h: {60 * g1:.2f} SAR; a month: {p['hours_per_month'] * g1:.2f} SAR")
    print(f"session 4 s2 for 90 s: {max(90, p['vm_minimum_seconds']) / 3600 * p['vm']['s2']['per_hour']:.4f} SAR; for 20 s: "
          f"{max(20, p['vm_minimum_seconds']) / 3600 * p['vm']['s2']['per_hour']:.4f} SAR")
    tin, tout = 3000 * 250, 3000 * 20
    print(f"session 4 3,000 quotes summarised by a hosted model, 250 tokens in and 20 out each: "
          f"{tin / 1000 * p['hosted_model_tokens']['input_per_1000'] + tout / 1000 * p['hosted_model_tokens']['output_per_1000']:.2f} SAR")


if __name__ == "__main__":
    {"day1": day1, "day2": day2, "day3": day3, "day4": day4}[sys.argv[1]]()
