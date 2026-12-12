# -*- coding: utf-8 -*-
"""控制通道文本块的流式解析入口。"""


class BlockStream:
    """把任意切分的字节流还原成块序列。

    feed(data: bytes) -> list[tuple[int, bytes, bytes, bytes]]：交付本次已闭合的块。
    finish() -> list[tuple[int, bytes, bytes, bytes]]：流结束时收尾。
    errors:int：被判为畸形的块数量。

    块为 (id, kind, body, tag)，kind 与 tag 为字节串，tag 缺省为空字节串。
    """

    def __init__(self):
        self.errors = 0
        raise NotImplementedError("文本块解析尚未实现")

    def feed(self, data):
        raise NotImplementedError("文本块解析尚未实现")

    def finish(self):
        raise NotImplementedError("文本块解析尚未实现")
