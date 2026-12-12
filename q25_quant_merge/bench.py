# -*- coding: utf-8 -*-
"""打印吞吐与常驻指标。"""
import time
import tracemalloc

import cases
from core import MergeReplayer


def main():
    wire = cases.bench_wire()
    r = MergeReplayer(cases.NPARAM)
    t0 = time.perf_counter()
    for i in range(0, len(wire), 65536):
        r.push(wire[i:i + 65536])
    vals = r.finish()
    dt = time.perf_counter() - t0
    print("frames=32768 seconds=%.3f frames_per_second=%d" % (dt, 32768 / dt))
    print("params=%d" % len(vals))

    wire = cases.bench_wire()
    tracemalloc.start()
    r = MergeReplayer(cases.NPARAM)
    for i in range(0, len(wire), 4096):
        r.push(wire[i:i + 4096])
    r.finish()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print("peak_kib=%.1f" % (peak / 1024.0))


main()
