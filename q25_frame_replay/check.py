# -*- coding: utf-8 -*-
"""验收：任意切分等价、畸形鲁棒、五类输入、两条资源预算。"""
import random
import time
import tracemalloc

import cases
from core import Replayer

MEM_LIMIT = 96
TP_LIMIT = 600000
MEM_LIMIT_LOOSE = 512
TP_LIMIT_LOOSE = 1500000

def drain(wire, sizes):
    r = Replayer()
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
    if n <= 65536:
        yield [1] * (n or 1)
        yield [3] * (n // 3 + 1)
    rnd = random.Random(0xC0FFEE)
    for _ in range(3):
        yield [rnd.randrange(1, 4096) for _ in range(64)]


def main():
    seen = 0
    for name in sorted(cases.CASES):
        wire = cases.CASES[name]
        gold = cases.GOLD[name]
        want = [tuple(x) for x in gold["records"]]
        for sizes in splits(wire):
            got, errors = drain(wire, sizes)
            assert got == want, "%s 记录序列不一致：%d != %d" % (name, len(got), len(want))
            assert errors == gold["errors"], "%s 畸形判定不一致：%d != %d" % (
                name, errors, gold["errors"])
        seen += len(want)

    r = Replayer()
    assert r.feed(b"") == [] and r.finish() == [], "空输入处理不正确"
    r = Replayer()
    r.feed(cases.CASES["malformed_only"])
    tail = []
    for j in range(0, len(cases.CASES["mixed"]), 37):
        tail.extend(r.feed(cases.CASES["mixed"][j:j + 37]))
    tail.extend(r.finish())
    assert [tuple(x) for x in tail] == [tuple(x) for x in cases.GOLD["mixed"]["records"]], \
        "畸形样本之后无法继续交付记录"

    rnd = random.Random(4242)
    n = 20000
    good = b"".join(
        cases.token(cases.TAG_VAR, bytes([rnd.randrange(256)])) for _ in range(n))
    r = Replayer()
    tracemalloc.start()
    delivered = 0
    for i in range(0, len(good), 4096):
        delivered += len(r.feed(good[i:i + 4096]))
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert delivered == n, "长流交付条数不足：%d" % delivered
    assert peak <= MEM_LIMIT * 1024, "峰值常驻超标：%.1f KiB" % (peak / 1024.0)

    wire = cases.bench_stream()
    r = Replayer()
    t0 = time.perf_counter()
    delivered = 0
    for i in range(0, len(wire), 65536):
        delivered += len(r.feed(wire[i:i + 65536]))
    r.finish()
    dt = time.perf_counter() - t0
    rate = delivered / dt
    assert rate >= TP_LIMIT, "吞吐不足：%.0f 帧/秒" % rate

    tight = peak <= MEM_LIMIT * 1024 and rate >= TP_LIMIT
    loose = peak <= MEM_LIMIT_LOOSE * 1024 and rate >= TP_LIMIT_LOOSE
    assert tight or loose, "两条预算组合都不达标：%.0f KiB / %.0f 帧/秒" % (
        peak / 1024.0, rate)
    print("OK q25_frame_replay records=%d peak=%dKiB rate=%d/s" % (
        seen, int(peak / 1024), int(rate)))


main()
