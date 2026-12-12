# -*- coding: utf-8 -*-
"""采样记录聚合入口。"""


class InvariantRoller:
    """把任意批次投递的采样记录聚合成桶级统计。

    ingest(data: bytes) -> None：接受任意切分的字节，记录可以跨批次。
    snapshot() -> tuple：只读快照，返回
        (received, accepted, rejected, pending, buckets)
      received 为收到的完整记录数，accepted 为有效记录数，rejected 为被判无效的
      记录数，pending 为尚未凑成一条记录的字节数；buckets 为按桶号升序排列的
      (bucket, count, weight_sum, mean) 元组，mean 为桶内按权重加权的均值。
    """

    def __init__(self):
        raise NotImplementedError("统计聚合尚未实现")

    def ingest(self, data):
        raise NotImplementedError("统计聚合尚未实现")

    def snapshot(self):
        raise NotImplementedError("统计聚合尚未实现")
