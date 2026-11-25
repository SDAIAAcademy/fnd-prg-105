"""Load one weight file one way, in a fresh process, and print what it added to memory.

    uv run python load_one.py weights/S_fp16.npy loader
Ways: read (np.load as stored), loader (loader.load_weights), mmap (a memory map, untouched),
mmap-touched (a memory map, then every number read once).
"""
import json
import sys
import time

import numpy as np
import psutil

import loader

path, way = sys.argv[1], sys.argv[2]
proc = psutil.Process()
before = proc.memory_info().rss
t = time.perf_counter()
if way == "read":
    w = np.load(path)
elif way == "loader":
    w = loader.load_weights(path)
elif way == "mmap":
    w = np.load(path, mmap_mode="r")
elif way == "mmap-touched":
    w = np.load(path, mmap_mode="r")
    float(w.sum(dtype=np.float64))
else:
    raise SystemExit(f"no way {way}")
seconds = time.perf_counter() - t
after = proc.memory_info().rss
print(json.dumps({"file": path.split("/")[-1], "way": way, "dtype": str(w.dtype), "added_mib": round((after - before) / 2**20, 1),
                  "seconds": round(seconds, 3)}))
