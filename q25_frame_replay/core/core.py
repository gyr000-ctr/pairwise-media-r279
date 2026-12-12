# -*- coding: utf-8 -*-
"""帧流重组入口。"""


class Replayer:
    """把任意切分的帧流还原成记录序列。

    feed(data: bytes) -> list[tuple[int, bytes]]：交付本次已完整的记录。
    finish() -> list[tuple[int, bytes]]：流结束时收尾。
    errors:int：截至目前被判为畸形的帧数量。

    记录为 (类型, 载荷)：类型 1/4/2 分别是 4 字节、n 字节、n 字节载荷；
    类型 3 为 2 字节可选字段或空字节串；类型 5 为空字节串。
    """

    def __init__(self):
        self.errors = 0
        raise NotImplementedError("帧流重组尚未实现")

    def feed(self, data):
        raise NotImplementedError("帧流重组尚未实现")

    def finish(self):
        raise NotImplementedError("帧流重组尚未实现")
