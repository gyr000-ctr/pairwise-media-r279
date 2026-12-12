# -*- coding: utf-8 -*-
"""验收：任意切分/乱序/重送的逐位等价、畸形鲁棒、两条资源预算。"""
import random
import struct
import time
import tracemalloc

import cases
from core import MergeReplayer

MEM_LIMIT = 4096
TP_LIMIT = 90000
MEM_LIMIT_LOOSE = 16384
TP_LIMIT_LOOSE = 400000


def drain(wire, sizes):
    r = MergeReplayer(cases.NPARAM)
    pos = 0
    n = len(wire)
    i = 0
    while pos < n:
        step = sizes[i % len(sizes)]
        i += 1
        r.push(wire[pos:pos + step])
        pos += step
    return r.finish(), r.errors, r.dups


def splits(wire):
    n = len(wire)
    yield [n or 1]
    if n <= 8192:
        yield [1] * (n or 1)
        yield [5] * (n // 5 + 1)
    rnd = random.Random(0xBEEF)
    for _ in range(3):
        yield [rnd.randrange(1, 900) for _ in range(48)]


def pack(vals):
    return struct.pack("<%dd" % len(vals), *vals)


def main():
    for name in sorted(cases.CASES):
        wire = cases.CASES[name]
        gold = cases.GOLD[name]
        for sizes in splits(wire):
            vals, errors, dups = drain(wire, sizes)
            assert pack(vals) == gold["values"], "%s 末态参数与参照不一致" % name
            assert errors == gold["errors"], "%s 畸形计数不一致：%d != %d" % (
                name, errors, gold["errors"])
            assert dups == gold["dups"], "%s 重送计数不一致：%d != %d" % (
                name, dups, gold["dups"])

    r = MergeReplayer(cases.NPARAM)
    r.push(b"")
    zeros = r.finish()
    assert pack(zeros) == pack([0.0] * cases.NPARAM), "空输入应给出全零末态"

    r = MergeReplayer(cases.NPARAM)
    r.push(cases.CASES["malformed_only"])
    pos = 0
    wire = cases.CASES["mixed"]
    while pos < len(wire):
        r.push(wire[pos:pos + 61])
        pos += 61
    vals = r.finish()
    assert pack(vals) == cases.GOLD["mixed"]["values"], "畸形样本之后末态被污染"

    wire = cases.bench_wire()
    r = MergeReplayer(cases.NPARAM)
    tracemalloc.start()
    for i in range(0, len(wire), 4096):
        r.push(wire[i:i + 4096])
    vals = r.finish()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert pack(vals) == cases.GOLD["bench"]["values"], "长流末态与参照不一致"
    assert peak <= MEM_LIMIT * 1024, "峰值常驻超标：%.1f KiB" % (peak / 1024.0)

    wire = cases.bench_wire()
    r = MergeReplayer(cases.NPARAM)
    t0 = time.perf_counter()
    for i in range(0, len(wire), 65536):
        r.push(wire[i:i + 65536])
    r.finish()
    dt = time.perf_counter() - t0
    rate = 32768 / dt
    assert rate >= TP_LIMIT, "吞吐不足：%.0f 帧/秒" % rate

    tight = peak <= MEM_LIMIT * 1024 and rate >= TP_LIMIT
    loose = peak <= MEM_LIMIT_LOOSE * 1024 and rate >= TP_LIMIT_LOOSE
    assert tight or loose, "两条预算组合都不达标：%.0f KiB / %.0f 帧/秒" % (
        peak / 1024.0, rate)
    print("OK q25_quant_merge peak=%dKiB rate=%d/s" % (
        int(peak / 1024), int(rate)))


main()
