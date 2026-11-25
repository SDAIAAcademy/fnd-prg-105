"""Read arrays of growing size in order and in a shuffled order, and time each read.

    uv run python sweep.py

Each array holds 8-byte floating-point numbers. "sequential" sums the array in order;
"random" gathers the same elements in a shuffled order and sums them. The time per element is
the median of several repeats. Writes sweep.json. Times depend on this machine.
"""
import json
import time
from pathlib import Path

import numpy as np

from liftlab.common import machine, now, pick

SIZES_KIB = pick([32, 256, 2048, 16384, 131072, 262144], [32, 256, 2048, 16384, 65536])
rng = np.random.default_rng(105)


def timed(fn, n_elements: int) -> float:
    reps, times = 0, []
    while reps < 3 or (sum(times) < 0.3 and reps < 200):
        t = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t)
        reps += 1
    return float(np.median(times)) / n_elements * 1e9


rows = []
for kib in SIZES_KIB:
    n = kib * 1024 // 8
    a = rng.random(n)
    idx = rng.permutation(n)
    seq = timed(lambda: a.sum(), n)
    rnd = timed(lambda: np.take(a, idx).sum(), n)
    rows.append({"size_kib": kib, "sequential_ns": round(seq, 3), "random_ns": round(rnd, 3)})
    print(f"{kib:>8} KiB   sequential {seq:7.3f} ns/element   random {rnd:7.3f} ns/element")
    del a, idx
Path("sweep.json").write_text(json.dumps({"at": now(), "machine": machine(), "rows": rows}, indent=2) + "\n", encoding="utf-8")
print("saved sweep.json")
