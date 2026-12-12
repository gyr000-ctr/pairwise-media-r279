# -*- coding: utf-8 -*-
"""量化梯度帧的末态合成入口。"""


class MergeReplayer:
    """把任意切分、乱序、重送的量化梯度帧合成末态参数。

    push(data: bytes) -> None：接受任意切分的字节，一帧可跨多次投递。
    finish() -> list[float]：末态参数，首次调用后不再变化。
    errors:int：畸形帧数量；dups:int：重送帧数量。

    同一 (step, shard) 只应计入一次；末态参数为所有被接受帧的精确和。
    """

    def __init__(self, nparams):
        self.nparams = nparams
        self.errors = 0
        self.dups = 0
        raise NotImplementedError("末态合成尚未实现")

    def push(self, data):
        raise NotImplementedError("末态合成尚未实现")

    def finish(self):
        raise NotImplementedError("末态合成尚未实现")
