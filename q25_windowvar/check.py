
"""公开检查：只验性质与预算，不给算法（隐藏构造在验收侧注入）。"""
import math
import sys

import cases
import core


def fail(msg):
    print("FAIL %s" % msg)
    sys.exit(1)


def exact_windows(data, w):
    out = []
    for i in range(len(data) - w + 1):
        win = data[i:i + w]
        m = math.fsum(win) / w
        out.append(math.fsum((v - m) * (v - m) for v in win) / w)
    return out


def tol(truth):
    return 1e-9 * max(1.0, abs(truth))


def main():
    # 性质 1：与逐窗精确重算一致（隐藏构造含大偏置、零方差段、长流）
    for case, seed in (("drift", 7), ("burst", 11), ("step", 15), ("offset", 5001),
                       ("integer", 5002), ("long", 5003)):
        it, cnt, w = cases.stream(case, seed)
        data = list(it)
        core.reset_stats()
        got = core.window_variance(iter(data), w)
        st = core.stats()
        exp = exact_windows(data, w)
        if len(got) != len(exp):
            fail("%s windows %d != %d" % (case, len(got), len(exp)))
        worst = 0.0
        for a, b in zip(got, exp):
            if abs(a - b) > tol(b):
                fail("%s variance error %.3e over %.3e" % (case, abs(a - b), tol(b)))
            if abs(a - b) > worst:
                worst = abs(a - b)
        if st["peak"] > 2 * w:
            fail("%s resident %d over 2*%d" % (case, st["peak"], w))
        if st["steps"] > cnt["n"]:
            fail("%s steps %d over %d samples" % (case, st["steps"], cnt["n"]))

    # 性质 2：前缀稳定（长跑不许漂移）
    it, cnt, w = cases.stream("drift", 21)
    data = list(it)
    half = len(data) // 2
    short = core.window_variance(iter(data[:half]), w)
    full = core.window_variance(iter(data), w)
    if len(full) < len(short):
        fail("prefix shorter than expected")
    for a, b in zip(short, full):
        if abs(a - b) > 1e-12 * max(1.0, abs(a)):
            fail("prefix value drifted: %.3e vs %.3e" % (a, b))

    # 性质 3：结果非负，且窗口未填满时不给值
    if any(v < 0.0 for v in full):
        fail("negative variance")
    it3, cnt3, w3 = cases.stream("drift", 23)
    if core.window_variance(it3, cnt3["n"] + 5) != []:
        fail("window longer than stream should give empty result")

    # 性质 4：非法窗口长度
    it4, _, _ = cases.stream("drift", 7)
    try:
        core.window_variance(it4, 0)
        fail("w=0 should raise")
    except ValueError:
        pass

    # 性质 5：工具链可用
    import bench
    bench.main()
    print("OK windowvar")
    sys.exit(0)


if __name__ == "__main__":
    main()
