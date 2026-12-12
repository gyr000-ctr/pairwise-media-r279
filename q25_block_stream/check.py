# -*- coding: utf-8 -*-
"""验收：任意切分等价、畸形鲁棒、五类输入、两条资源预算。"""
import random
import time
import tracemalloc

import cases
from core import BlockStream

MEM_LIMIT = 256
TP_LIMIT = 60000
MEM_LIMIT_LOOSE = 1024
TP_LIMIT_LOOSE = 200000


def drain(wire, sizes):
    r = BlockStream()
    out = []
    pos = 0
    n = len(wire)
    i = 0
    while pos < n:
        step = sizes[i % len(sizes)]
        i += 1
        out.extend(r.feed(wire[pos:pos + step]))
        pos += step
    out.extend(r.finish())
    return out, r.errors


def splits(wire):
    n = len(wire)
    yield [n or 1]
    if n <= 32768:
        yield [1] * (n or 1)
        yield [7] * (n // 7 + 1)
    rnd = random.Random(0x1357)
    for _ in range(3):
        yield [rnd.randrange(1, 3000) for _ in range(48)]


def main():
    seen = 0
    for name in sorted(cases.CASES):
        wire = cases.CASES[name]
        gold = cases.GOLD[name]
        want = [tuple(x) for x in gold["blocks"]]
        for sizes in splits(wire):
            got, errors = drain(wire, sizes)
            assert got == want, "%s 块序列不一致：%d != %d" % (name, len(got), len(want))
            assert errors == gold["errors"], "%s 畸形块计数不一致：%d != %d" % (
                name, errors, gold["errors"])
        seen += len(want)

    r = BlockStream()
    assert r.feed(b"") == [] and r.finish() == [], "空输入处理不正确"

    r = BlockStream()
    r.feed(cases.CASES["malformed_only"])
    tail = []
    pos = 0
    wire = cases.CASES["clean"]
    while pos < len(wire):
        tail.extend(r.feed(wire[pos:pos + 53]))
        pos += 53
    tail.extend(r.finish())
    assert [tuple(x) for x in tail] == [tuple(x) for x in cases.GOLD["clean"]["blocks"]], \
        "畸形块之后无法继续交付"

    wire = cases.bench_wire()
    r = BlockStream()
    tracemalloc.start()
    delivered = 0
    for i in range(0, len(wire), 4096):
        delivered += len(r.feed(wire[i:i + 4096]))
    r.finish()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert delivered == 120000, "长流交付块数不足：%d" % delivered
    assert peak <= MEM_LIMIT * 1024, "峰值常驻超标：%.1f KiB" % (peak / 1024.0)

    wire = cases.bench_wire()
    r = BlockStream()
    t0 = time.perf_counter()
    delivered = 0
    for i in range(0, len(wire), 65536):
        delivered += len(r.feed(wire[i:i + 65536]))
    r.finish()
    dt = time.perf_counter() - t0
    rate = delivered / dt
    assert rate >= TP_LIMIT, "吞吐不足：%.0f 块/秒" % rate

    tight = peak <= MEM_LIMIT * 1024 and rate >= TP_LIMIT
    loose = peak <= MEM_LIMIT_LOOSE * 1024 and rate >= TP_LIMIT_LOOSE
    assert tight or loose, "两条预算组合都不达标：%.0f KiB / %.0f 块/秒" % (
        peak / 1024.0, rate)
    print("OK q25_block_stream blocks=%d peak=%dKiB rate=%d/s" % (
        seen, int(peak / 1024), int(rate)))


main()
