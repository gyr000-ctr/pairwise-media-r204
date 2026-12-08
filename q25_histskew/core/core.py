
"""分位摘要（现象：同一批样本换顺序或换分辨率后估计值不一致）。"""

_STATS = {"reads": 0, "peak": 0}


def reset_stats():
    _STATS["reads"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def quantiles(values, qs, bins=64):
    """values: 一次性浮点样本流；qs: 0~1 的分位点列表；bins: 分辨率参数。

    返回与 qs 等长的估计列表。
    """
    raise NotImplementedError
