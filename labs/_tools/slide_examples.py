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


if __name__ == "__main__":
    {"day1": day1, "day2": day2}[sys.argv[1]]()
