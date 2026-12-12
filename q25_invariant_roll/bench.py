# -*- coding: utf-8 -*-
"""打印吞吐与常驻指标。"""
import time
import tracemalloc

import cases
from core import InvariantRoller


def main():
    wire = cases.bench_wire()
    r = InvariantRoller()
    t0 = time.perf_counter()
    for i in range(0, len(wire), 65536):
        r.ingest(wire[i:i + 65536])
    snap = r.snapshot()
    dt = time.perf_counter() - t0
    print("records=%d seconds=%.3f records_per_second=%d" % (
        snap[0], dt, snap[0] / dt))
    print("buckets=%d" % len(snap[4]))

    wire = cases.bench_wire()
    tracemalloc.start()
    r = InvariantRoller()
    for i in range(0, len(wire), 4096):
        r.ingest(wire[i:i + 4096])
    r.snapshot()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print("peak_kib=%.1f" % (peak / 1024.0))


main()
