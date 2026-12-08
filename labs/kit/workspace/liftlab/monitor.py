"""A small resource monitor built on psutil, the same counters htop shows.

    with Monitor() as m:
        run_the_job()
    print(m.summary)

It samples this process and its children ten times a second: processor time, resident memory
(RSS) and bytes read and written. Where the operating system gives no per-process input and
output counters (macOS), the disk columns are left empty and a lab measures file sizes instead.
"""
from __future__ import annotations

import threading
import time

import psutil


def _io(p: psutil.Process):
    try:
        c = p.io_counters()
        return c.read_bytes, c.write_bytes
    except (AttributeError, psutil.Error, NotImplementedError):
        return None


class Monitor:
    def __init__(self, interval: float = 0.1):
        self.interval = interval
        self.proc = psutil.Process()
        self.samples: list[dict] = []
        self.summary: dict = {}
        self._stop = threading.Event()

    def _tree(self):
        try:
            return [self.proc, *self.proc.children(recursive=True)]
        except psutil.Error:
            return [self.proc]

    def _cpu(self, procs) -> float:
        total = 0.0
        for p in procs:
            try:
                t = p.cpu_times()
                total += t.user + t.system
            except psutil.Error:
                pass
        return total

    def _sample(self):
        procs = self._tree()
        rss = 0
        for p in procs:
            try:
                rss += p.memory_info().rss
            except psutil.Error:
                pass
        cpu = self._cpu(procs)
        # children that finished are no longer in the tree: keep the largest CPU total seen
        self._cpu_seen = max(self._cpu_seen, cpu + self._cpu_done)
        self.samples.append({"t": time.perf_counter() - self.t0, "rss": rss, "cpu": self._cpu_seen})
        self.peak_rss = max(self.peak_rss, rss)

    def _loop(self):
        while not self._stop.wait(self.interval):
            self._sample()

    def __enter__(self):
        self._cpu_done = 0.0
        self._cpu_seen = 0.0
        self.peak_rss = 0
        self.rss0 = self.proc.memory_info().rss
        self.io0 = _io(self.proc)
        t = self.proc.cpu_times()
        self.cpu0 = t.user + t.system
        self.t0 = time.perf_counter()
        self._sample()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        self._thread.join()
        wall = time.perf_counter() - self.t0
        self._sample()
        t = self.proc.cpu_times()
        # finished children are counted in children_user and children_system on POSIX; on
        # Windows they are gone, so the sampled maximum is the best estimate
        own = t.user + t.system - self.cpu0
        kids = getattr(t, "children_user", 0.0) + getattr(t, "children_system", 0.0)
        cpu = max(own + kids, self._cpu_seen - self.cpu0)
        io1 = _io(self.proc)
        read = write = None
        if self.io0 and io1:
            read = (io1[0] - self.io0[0]) / 2**20
            write = (io1[1] - self.io0[1]) / 2**20
        self.summary = {
            "wall_s": round(wall, 3),
            "cpu_s": round(cpu, 3),
            "cpu_busy_cores": round(cpu / wall, 2) if wall else 0.0,
            "rss_start_mib": round(self.rss0 / 2**20, 1),
            "rss_peak_mib": round(self.peak_rss / 2**20, 1),
            "read_mib": None if read is None else round(read, 1),
            "write_mib": None if write is None else round(write, 1),
            "logical_cpus": psutil.cpu_count(logical=True),
        }
        return False


def rss_mib() -> float:
    return round(psutil.Process().memory_info().rss / 2**20, 1)
