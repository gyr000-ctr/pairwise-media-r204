
"""滑窗方差（现象：窗口越界时数值抖动，跑久了偏差越积越大）。

做法：维护相对某个锚点 anchor 的增量统计 S = Σ(x-anchor)、
Q = Σ(x-anchor)^2。把数据先平移掉大偏置，再做 Q/w - (S/w)^2，
避免经典 Σx² - (Σx)²/w 在大偏置下的灾难性抵消。

增量减旧加新会留下舍入残差，长流上会累积；因此每走 w 步就用
math.fsum 从当前窗口缓冲精确重算一次 S/Q（摊还 O(1)），既不清零
历史也把误差截断在一个窗口内。缓冲始终只有 w 个样本。
"""
import math
from collections import deque

_STATS = {"peak": 0, "steps": 0}


def reset_stats():
    _STATS["peak"] = 0
    _STATS["steps"] = 0


def stats():
    return dict(_STATS)


def _variance_from_sums(s, q, w):
    """由平移后的 S/Q 求总体方差，并夹住舍入可能带来的微小负值。"""
    v = q / w - (s / w) * (s / w)
    return v if v > 0.0 else 0.0


def _rebase(buf, w):
    """以当前窗口最老的样本为锚点，用 fsum 精确重算平移后的统计量。"""
    a = buf[0]
    s = math.fsum(float(x) - a for x in buf)
    q = math.fsum((float(x) - a) * (float(x) - a) for x in buf)
    return a, s, q


def window_variance(values, w):
    """values: 一次性浮点样本流；w: 窗口长度。

    返回窗口填满之后每一步的总体方差（长度 = 样本数 - w + 1）。
    """
    if w <= 0:
        raise ValueError("window length must be positive")

    it = iter(values)
    buf = deque()

    # 填满第一个窗口；不足一个窗口时按约定不产生任何结果。
    while len(buf) < w:
        try:
            v = float(next(it))
        except StopIteration:
            return []
        buf.append(v)
        _STATS["steps"] += 1
        if len(buf) > _STATS["peak"]:
            _STATS["peak"] = len(buf)

    anchor, s, q = _rebase(buf, w)
    out = [_variance_from_sums(s, q, w)]
    since_rebase = 0

    for v in it:
        v = float(v)
        _STATS["steps"] += 1

        old = buf.popleft()
        buf.append(v)
        if len(buf) > _STATS["peak"]:
            _STATS["peak"] = len(buf)

        y_new = v - anchor
        y_old = old - anchor
        s += y_new - y_old
        q += y_new * y_new - y_old * y_old
        out.append(_variance_from_sums(s, q, w))

        since_rebase += 1
        if since_rebase >= w:
            # 定期用缓冲精确重置锚点与累加和，阻止增量残差随流长漂移。
            anchor, s, q = _rebase(buf, w)
            since_rebase = 0

    return out
