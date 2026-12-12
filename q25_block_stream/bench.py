# -*- coding: utf-8 -*-
"""打印吞吐与常驻指标。"""
import time
import tracemalloc

import cases
from core import BlockStream


def main():
    wire = cases.bench_wire()
    r = BlockStream()
    t0 = time.perf_counter()
    total = 0
    for i in range(0, len(wire), 65536):
        total += len(r.feed(wire[i:i + 65536]))
    r.finish()
    dt = time.perf_counter() - t0
    print("blocks=%d seconds=%.3f blocks_per_second=%d" % (total, dt, total / dt))

    wire = cases.bench_wire()
    tracemalloc.start()
    r = BlockStream()
    for i in range(0, len(wire), 4096):
        r.feed(wire[i:i + 4096])
    r.finish()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print("peak_kib=%.1f" % (peak / 1024.0))


main()
