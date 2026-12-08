
"""跨进程梯度归约（现象：各进程的缩放因子不同时结果与全精度对不上）。"""

_STATS = {"peak": 0, "adds": 0}


def reset_stats():
    _STATS["peak"] = 0
    _STATS["adds"] = 0


def stats():
    return dict(_STATS)


def reduce_step(workers):
    """workers: [{"grads": [样本梯度...], "scale": 放大因子}]。

    返回按样本数平均、且已还原到全精度尺度的梯度。
    """
    raise NotImplementedError
