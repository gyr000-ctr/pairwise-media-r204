
"""公开检查：只验性质与预算，不给算法（隐藏构造在验收侧注入）。"""
import math
import sys

import cases
import core

QS = (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0)


def fail(msg):
    print("FAIL %s" % msg)
    sys.exit(1)


def toler(span):
    return 1e-9 * max(1.0, span)


def conventions(d, qs):
    """三种常见分位口径，用于避开约定差异。"""
    n = len(d)
    exp = {}
    for mode in ("low", "high", "interp"):
        vals = []
        for q in qs:
            if mode == "low":
                i = min(n - 1, int(math.floor(q * n)))
                vals.append(d[i])
            elif mode == "high":
                i = max(0, min(n - 1, int(math.ceil(q * n)) - 1))
                vals.append(d[i])
            else:
                pos = q * (n - 1)
                lo = int(pos)
                hi = min(n - 1, lo + 1)
                w = pos - lo
                vals.append(d[lo] * (1.0 - w) + d[hi] * w)
        exp[mode] = vals
    return exp


def main():
    # 性质 1：与精确分位的偏差（隐藏构造覆盖大尺度、重尾、全等值）
    for case, seed in (("dense", 7), ("skewed", 11), ("plateau", 12),
                       ("spread", 5001), ("dup", 5002), ("flat", 5003)):
        it, cnt = cases.sample(case, seed)
        data = list(it)
        got = core.quantiles(iter(data), list(QS), 64)
        if len(got) != len(QS):
            fail("%s returned %d values" % (case, len(got)))
        span = max(data) - min(data)
        err = min(max(abs(a - b) for a, b in zip(got, exp))
                  for exp in conventions(sorted(data), QS).values())
        if err > toler(span):
            fail("%s error %.3e over %.3e" % (case, err, toler(span)))
        if min(got) < min(data) - toler(span) or max(got) > max(data) + toler(span):
            fail("%s estimate outside value range" % case)

    # 性质 2：结果只取决于样本集合，与到达顺序无关
    it, cnt = cases.sample("dense", 21)
    data = list(it)
    base = core.quantiles(iter(data), list(QS), 64)
    span = max(data) - min(data)
    for seed in (31, 32):
        it2, _ = cases.sample("dense", 21)
        perm = list(it2)
        rnd = seed
        for i in range(len(perm) - 1, 0, -1):
            rnd = (rnd * 1103515245 + 12345) & 0x7FFFFFFF
            j = rnd % (i + 1)
            perm[i], perm[j] = perm[j], perm[i]
        other = core.quantiles(iter(perm), list(QS), 64)
        if max(abs(a - b) for a, b in zip(base, other)) > toler(span):
            fail("order changed the estimate (seed=%d)" % seed)

    # 性质 3：分辨率参数取 16 到 4096 之间任意值，结果必须一致
    for b in (16, 257, 4096):
        it2, _ = cases.sample("dense", 21)
        other = core.quantiles(it2, list(QS), b)
        if max(abs(a - c) for a, c in zip(base, other)) > toler(span):
            fail("bins=%d changed the estimate" % b)

    # 性质 4：单样本、单遍预算
    it2, c2 = cases.sample("tiny", 5)
    one = core.quantiles(it2, [0.0, 0.5, 1.0], 64)
    if any(abs(v - 2.0) > 1e-12 for v in one):
        fail("single sample case wrong")
    it3, c3 = cases.sample("skewed", 41)
    core.reset_stats()
    core.quantiles(it3, [0.5], 64)
    if c3["reads"] > c3["n"]:
        fail("stream read %d times for %d samples" % (c3["reads"], c3["n"]))
    if core.stats()["peak"] > c3["n"]:
        fail("peak %d over %d samples" % (core.stats()["peak"], c3["n"]))

    # 性质 5：空流与越界分位必须报错
    for bad in (iter([]),):
        try:
            core.quantiles(bad, [0.5], 64)
            fail("empty stream should raise")
        except ValueError:
            pass
    it4, _ = cases.sample("dense", 7)
    try:
        core.quantiles(it4, [1.5], 64)
        fail("out of range quantile should raise")
    except ValueError:
        pass

    # 性质 6：工具链可用
    import bench
    bench.main()
    print("OK histskew")
    sys.exit(0)


if __name__ == "__main__":
    main()
