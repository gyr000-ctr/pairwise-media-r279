# -*- coding: utf-8 -*-
"""种子语料：汇聚链路上的量化梯度帧（种子固定，可重复生成；无外部依赖）。

线上格式（一帧 = 外层 2 字节小端长度 + 帧体）：
  帧体 = 0xA5 + step(uint32) + shard(uint16) + nparams(uint16) + exponent(int8)
         + nparams 个 int32 + 1 字节异或校验
  校验覆盖帧体内除校验字节外的所有字节；exponent 是 2 的幂次缩放。
"""
import base64
import marshal
import random
import struct

MAGIC = 0xA5
NPARAM = 32
EMIN = -24
EMAX = 24


def crc(data):
    x = 0
    for b in data:
        x ^= b
    return x


def frame(step, shard, exp, values, nparams=NPARAM, magic=MAGIC, crc_delta=0,
          outer=None, extra=b""):
    body = struct.pack("<BIHHb", magic, step, shard, nparams, exp)
    body += b"".join(struct.pack("<i", v) for v in values)
    body += extra
    body += bytes([crc(body) ^ crc_delta])
    n = len(body) if outer is None else outer
    return struct.pack("<H", n) + body


def draw(rnd, nparams=NPARAM):
    return [rnd.randrange(-(1 << 31), 1 << 31) for _ in range(nparams)]


def _bad(rnd, step):
    good = draw(rnd)
    return [
        frame(step, 0, 3, good, magic=0x5A),
        frame(step, 1, 3, good, crc_delta=0xFF),
        frame(step, 2, 99, good),
        frame(step, 3, 3, good[:8]),
        frame(step, 4, 3, good, nparams=NPARAM * 2),
        struct.pack("<H", 0),
        struct.pack("<H", 5) + bytes([MAGIC, 1, 2, 3, 4]),
    ]


def streams(seed=515151):
    rnd = random.Random(seed)
    out = {}

    keys = [(s, h) for s in range(90) for h in range(4)]
    frames = [frame(s, h, rnd.randrange(EMIN, EMAX + 1), draw(rnd)) for s, h in keys]
    rnd.shuffle(frames)
    mixed = bytearray()
    for i, f in enumerate(frames):
        mixed += f
        if i % 17 == 0:
            mixed += frames[rnd.randrange(len(frames))]
    out["mixed"] = bytes(mixed)

    f0 = frame(7, 3, -5, draw(rnd))
    out["single"] = f0
    out["empty"] = b""
    out["dups"] = f0 * 5 + frame(7, 3, 9, draw(rnd)) * 3

    bad = _bad(rnd, 1000)
    seq = []
    for i in range(24):
        if i % 2:
            seq.append(bad[i % len(bad)])
        else:
            seq.append(frame(200 + i, i % 4, rnd.randrange(EMIN, EMAX + 1), draw(rnd)))
    out["malformed_between"] = b"".join(seq)

    out["malformed_only"] = b"".join(bad)
    out["truncated"] = frame(9, 0, 0, draw(rnd)) + frame(9, 1, 0, draw(rnd))[:7]
    return out


def bench_wire(n=32768, seed=8484):
    """预算用的长流：n 个互不相同的 (step, shard) 帧，乱序排布。"""
    rnd = random.Random(seed)
    frames = [frame(i >> 2, i & 3, rnd.randrange(EMIN, EMAX + 1), draw(rnd))
              for i in range(n)]
    rnd.shuffle(frames)
    return b"".join(frames)


_GOLD_B64 = (
    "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"
)
GOLD = marshal.loads(base64.b64decode(_GOLD_B64))
CASES = streams()
