"""Look up three names and time each lookup. The last one cannot resolve: names ending in .test
are reserved for testing and exist nowhere.

    uv run python names.py
"""
import json
import socket
import time
from pathlib import Path

rows = []
for name in ("localhost", "127.0.0.1", "parts-api.lift.test"):
    t = time.perf_counter()
    try:
        addrs = sorted({a[4][0] for a in socket.getaddrinfo(name, 443, type=socket.SOCK_STREAM)})
        result = ", ".join(addrs)
    except socket.gaierror as e:
        result = f"failed: {e.strerror}"
    ms = (time.perf_counter() - t) * 1000
    rows.append({"name": name, "result": result, "ms": round(ms, 2)})
    print(f"{name:<22}{ms:8.2f} ms  {result}")
Path("names.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
