# -*- coding: utf-8 -*-
"""验收：快照逐位等价、守恒不变量、半条记录、两条资源预算。"""
import random
import struct
import time
import tracemalloc

import cases
from core import InvariantRoller

MEM_LIMIT = 1024
TP_LIMIT = 600000
MEM_LIMIT_LOOSE = 4096
TP_LIMIT_LOOSE = 1200000


def norm(snap):
    received, accepted, rejected, pending, rows = snap
    return (received, accepted, rejected, pending,
            [(b, c, w, struct.pack("<d", m)) for b, c, w, m in rows])


def drain(wire, sizes):
    r = InvariantRoller()
    pos = 0
    n = len(wire)
    i = 0
    while pos < n:
        step = sizes[i % len(sizes)]
        i += 1
        r.ingest(wire[pos:pos + step])
        pos += step
    return r.snapshot()


def splits(wire):
    n = len(wire)
    yield [n or 1]
    if n <= 4096:
        yield [1] * (n or 1)
        yield [4] * (n // 4 + 1)
    rnd = random.Random(0x5EED)
    for _ in range(3):
        yield [rnd.randrange(1, 2000) for _ in range(32)]


def main():
    for name in sorted(cases.CASES):
        wire = cases.CASES[name]
        gold = cases.GOLD[name]
        want = (gold["received"], gold["accepted"], gold["rejected"], gold["pending"],
                [(b, c, w, bytes(m)) for b, c, w, m in gold["buckets"]])
        for sizes in splits(wire):
            snap = norm(drain(wire, sizes))
            assert snap == want, "%s 快照与参照不一致" % name
            received, accepted, rejected, pending, _ = snap
            assert accepted + rejected == received, "%s 收弃计数不守恒" % name
            assert pending < cases.REC, "%s 常驻的半条记录超长" % name

    r = InvariantRoller()
    r.ingest(b"")
    snap = r.snapshot()
    assert norm(snap) == (0, 0, 0, 0, []), "空输入快照不正确"
    assert norm(r.snapshot()) == norm(snap), "快照不幂等"

    r = InvariantRoller()
    r.ingest(cases.CASES["malformed_only"])
    pos = 0
    wire = cases.CASES["mixed"]
    while pos < len(wire):
        r.ingest(wire[pos:pos + 31])
        pos += 31
    snap = norm(r.snapshot())
    assert snap[1] == cases.GOLD["mixed"]["accepted"], "畸形记录之后统计被污染"

    wire = cases.bench_wire()
    r = InvariantRoller()
    tracemalloc.start()
    for i in range(0, len(wire), 4096):
        r.ingest(wire[i:i + 4096])
    snap = r.snapshot()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert snap[0] == 500000 and snap[1] == 500000, "长流记录数不正确"
    assert peak <= MEM_LIMIT * 1024, "峰值常驻超标：%.1f KiB" % (peak / 1024.0)

    wire = cases.bench_wire()
    r = InvariantRoller()
    t0 = time.perf_counter()
    for i in range(0, len(wire), 65536):
        r.ingest(wire[i:i + 65536])
    snap = r.snapshot()
    dt = time.perf_counter() - t0
    rate = snap[0] / dt
    assert rate >= TP_LIMIT, "吞吐不足：%.0f 条/秒" % rate

    tight = peak <= MEM_LIMIT * 1024 and rate >= TP_LIMIT
    loose = peak <= MEM_LIMIT_LOOSE * 1024 and rate >= TP_LIMIT_LOOSE
    assert tight or loose, "两条预算组合都不达标：%.0f KiB / %.0f 条/秒" % (
        peak / 1024.0, rate)
    print("OK q25_invariant_roll peak=%dKiB rate=%d/s" % (
        int(peak / 1024), int(rate)))


main()
