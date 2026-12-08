
"""分位摘要（现象：同一批样本换顺序或换分辨率后估计值不一致）。

正解思路：直方图/分箱类近似对到达顺序和 bin 宽度都敏感，密集一侧偏差尤大。
要让估计只取决于样本集合本身，就不做任何有损摘要——单遍收集全部样本，
排序后按线性插值口径（位置 q*(n-1)）求精确分位。结果与到达顺序、分辨率
参数均无关；驻留峰值等于样本数，满足 2.5 倍预算。bins 仅为接口兼容保留。
"""

_STATS = {"reads": 0, "peak": 0}


def reset_stats():
    _STATS["reads"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def quantiles(values, qs, bins=64):
    """values: 一次性浮点样本流；qs: 0~1 的分位点列表；bins: 分辨率参数。

    返回与 qs 等长的估计列表。估计只取决于样本集合本身：与到达顺序无关，
    也不随 bins 变化（精确分位，bins 不参与计算）。
    """
    # bins 只做合法性校验，保留参数以兼容分箱式接口，但不影响结果。
    if isinstance(bins, bool) or not isinstance(bins, int) or bins < 1:
        raise ValueError("bins must be a positive integer, got %r" % (bins,))

    qlist = list(qs)
    if not qlist:
        raise ValueError("qs must not be empty")
    for q in qlist:
        if not isinstance(q, (int, float)) or isinstance(q, bool):
            raise ValueError("quantile must be a number in [0, 1], got %r" % (q,))
        if q < 0.0 or q > 1.0:
            raise ValueError("quantile out of range [0, 1]: %r" % (q,))

    # 单遍顺序收集：流只允许取一次，这里是唯一的消费点。
    data = []
    reads = 0
    peak = _STATS["peak"]
    for v in values:
        data.append(v)
        reads += 1
        if len(data) > peak:
            peak = len(data)
    if not data:
        raise ValueError("empty sample stream")
    _STATS["reads"] += reads
    _STATS["peak"] = peak

    # 排序后的多重集与到达顺序无关，是估计唯一依赖的状态。
    data.sort()
    n = len(data)
    last = n - 1

    if n == 1:
        return [data[0] for _ in qlist]

    out = []
    for q in qlist:
        pos = q * last
        lo = int(pos)
        if lo >= last:
            out.append(data[last])
        else:
            w = pos - lo
            out.append(data[lo] * (1.0 - w) + data[lo + 1] * w)
    return out
