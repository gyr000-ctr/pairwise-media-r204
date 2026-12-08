
"""滑窗方差（现象：窗口越界时数值抖动，跑久了偏差越积越大）。"""

_STATS = {"peak": 0, "steps": 0}


def reset_stats():
    _STATS["peak"] = 0
    _STATS["steps"] = 0


def stats():
    return dict(_STATS)


def window_variance(values, w):
    """values: 一次性浮点样本流；w: 窗口长度。

    返回窗口填满之后每一步的总体方差（长度 = 样本数 - w + 1）。
    """
    raise NotImplementedError
