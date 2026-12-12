# -*- coding: utf-8 -*-
"""打印吞吐与常驻指标。"""
import time
import tracemalloc

import cases
from core import Replayer


def run(chunk):
    wire = cases.bench_stream()
    r = Replayer()
    total = 0
    t0 = time.perf_counter()
    for i in range(0, len(wire), chunk):
        total += len(r.feed(wire[i:i + chunk]))
    r.finish()
    return total, time.perf_counter() - t0


def main():
    total, dt = run(65536)
    print("frames=%d seconds=%.3f frames_per_second=%d" % (total, dt, total / dt))
    wire = cases.bench_stream()
    tracemalloc.start()
    r = Replayer()
    total = 0
    for i in range(0, len(wire), 4096):
        total += len(r.feed(wire[i:i + 4096]))
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print("frames=%d peak_kib=%.1f" % (total, peak / 1024.0))


main()
