
"""跨进程梯度归约（各进程缩放因子不同时，先按本进程因子还原再逐样本平均）。

关键做法：每个样本梯度在进入累加器之前，先除以它所属进程自己的 scale，
还原到真实尺度；归约只在同一尺度上进行，最后按样本总数取平均。
全程只驻留一个宽度为 width 的累加向量，逐样本流式处理，不拼接大数组，
每个梯度元素恰好贡献一次加法。
"""

_STATS = {"peak": 0, "adds": 0}


def reset_stats():
    _STATS["peak"] = 0
    _STATS["adds"] = 0


def stats():
    return dict(_STATS)


def reduce_step(workers):
    """workers: [{"grads": [样本梯度...], "scale": 放大因子}]。

    返回按样本数平均、且已还原到全精度尺度的梯度。

    异常：
      ValueError: 空批、scale 为 0、分片间向量宽度不一致、或没有任何样本。
    """
    if not workers:
        raise ValueError("empty batch: no worker shards")

    # 第一遍：纯校验并确定宽度/样本数，异常路径上不分配长向量。
    width = -1
    total = 0
    for wk in workers:
        s = wk["scale"]
        if s == 0.0:
            raise ValueError("zero loss scale")
        for vec in wk["grads"]:
            w = len(vec)
            if width < 0:
                width = w
            elif w != width:
                raise ValueError(
                    "gradient width mismatch: %d != %d" % (w, width))
            total += 1

    if width <= 0:
        raise ValueError("no samples in batch")

    # 唯一的宽度级驻留向量：累加器本身即输出，峰值恰好为 width。
    acc = [0.0] * width
    if width > _STATS["peak"]:
        _STATS["peak"] = width

    # 第二遍：流式归约。每个进程只算一次倒数，样本逐元素还原后累加，
    # 每个元素恰好一次加法；不缓存任何样本向量、不拼接大数组。
    adds = 0
    for wk in workers:
        inv_scale = 1.0 / wk["scale"]
        for vec in wk["grads"]:
            for i in range(width):
                acc[i] += vec[i] * inv_scale
            adds += width

    # 取平均是除法（不计加法），原地完成，不引入新向量。
    inv_n = 1.0 / total
    for i in range(width):
        acc[i] *= inv_n

    _STATS["adds"] += adds
    return acc
