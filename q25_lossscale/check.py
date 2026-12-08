
"""公开检查：只验性质与预算，不给算法（隐藏构造在验收侧注入）。"""
import math
import sys

import cases
import core


def fail(msg):
    print("FAIL %s" % msg)
    sys.exit(1)


def exact(workers):
    """全精度参考：把每个样本还原到真实尺度后按样本数取平均。"""
    width = len(workers[0]["grads"][0])
    cols = [[] for _ in range(width)]
    seen = 0
    for wk in workers:
        s = float(wk["scale"])
        for vec in wk["grads"]:
            seen += 1
            for i, v in enumerate(vec):
                cols[i].append(v / s)
    if not seen:
        raise ValueError("no samples")
    return [math.fsum(c) / seen for c in cols]


def tol(truth):
    return 1e-9 * max(1.0, abs(truth))


def main():
    # 性质 1：与全精度参考一致（隐藏构造含极端尺度跨度、单分片、空分片）
    for case, seed in (("uniform", 7), ("staggered", 11), ("ragged", 13),
                       ("wide", 5001), ("single", 5002), ("emptyshard", 5003)):
        workers, cnt = cases.shards(case, seed)
        core.reset_stats()
        got = core.reduce_step(workers)
        st = core.stats()
        exp = exact(workers)
        if len(got) != len(exp):
            fail("%s width %d != %d" % (case, len(got), len(exp)))
        for a, b in zip(got, exp):
            if abs(a - b) > tol(b):
                fail("%s error %.3e over %.3e" % (case, abs(a - b), tol(b)))
        width = len(exp)
        if st["peak"] > width:
            fail("%s peak %d over one sample width %d" % (case, st["peak"], width))
        if st["adds"] > cnt["elem"] + 4:
            fail("%s adds %d over %d elems" % (case, st["adds"], cnt["elem"]))

    # 性质 2：分片顺序不影响结果
    workers, _ = cases.shards("staggered", 21)
    base = core.reduce_step(workers)
    rev = core.reduce_step(list(reversed(workers)))
    if max(abs(a - b) for a, b in zip(base, rev)) > 1e-12 * max(1.0, max(abs(v) for v in base)):
        fail("worker order changed the result")

    # 性质 3：所有因子同比缩放后结果不变（含梯度同倍缩放）
    k = 7.0
    scaled = [{"grads": [[v * k for v in vec] for vec in wk["grads"]],
               "scale": float(wk["scale"]) * k} for wk in workers]
    same = core.reduce_step(scaled)
    if max(abs(a - b) for a, b in zip(base, same)) > 1e-9 * max(1.0, max(abs(v) for v in base)):
        fail("global scale rescale changed the result")

    # 性质 4：异常路径
    try:
        core.reduce_step([{"grads": [[1.0, 2.0]], "scale": 0.0}])
        fail("zero scale should raise")
    except ValueError:
        pass
    try:
        core.reduce_step([])
        fail("empty batch should raise")
    except ValueError:
        pass
    try:
        core.reduce_step([{"grads": [[1.0, 2.0]], "scale": 1.0},
                          {"grads": [[1.0]], "scale": 1.0}])
        fail("width mismatch should raise")
    except ValueError:
        pass

    # 性质 5：工具链可用
    import bench
    bench.main()
    print("OK lossscale")
    sys.exit(0)


if __name__ == "__main__":
    main()
