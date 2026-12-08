
"""公开检查：只验性质与预算，不给算法（隐藏构造在验收侧注入）。"""
import sys
import time
import tracemalloc

import cases
import core


def fail(msg):
    print("FAIL %s" % msg)
    sys.exit(1)


def slow_bits(value):
    """基准：逐位检查（只作对照，不是参考实现）。"""
    c = 0
    while value:
        c += value & 1
        value >>= 1
    return c


def main():
    # 性质 1：小整数与全 1、零值结果正确
    for seed in range(20):
        n, _ = cases.value("small", seed)
        if core.count_bits(n) != bin(n).count("1"):
            fail("small seed=%d wrong" % seed)
    for case in ("allones", "zero", "sparse"):
        n, bits = cases.value(case, 5)
        if core.count_bits(n) != bin(n).count("1"):
            fail("%s wrong" % case)

    # 性质 2：负数与非整数必须报错
    try:
        core.count_bits(-1)
        fail("negative should raise")
    except ValueError:
        pass
    try:
        core.count_bits(3.0)
        fail("float should raise")
    except TypeError:
        pass

    # 性质 3：加速比（同机同进程内对照逐位做法）
    n, bits = cases.value("wide", 11)
    t0 = time.perf_counter()
    a = slow_bits(n)
    tb = time.perf_counter() - t0
    t0 = time.perf_counter()
    b = core.count_bits(n)
    tc = time.perf_counter() - t0
    if a != b:
        fail("wide result wrong")
    ratio = tb / max(tc, 1e-9)
    if ratio < 8.0:
        fail("speedup %.2fx under 8x (%.4fms vs %.4fms)" % (ratio, tb * 1e3, tc * 1e3))

    # 性质 4：百万位量级上单次调用新增驻留不超过 8192 字节
    n2, bits2 = cases.value("huge", 9001)
    if core.count_bits(n2) != bin(n2).count("1"):
        fail("huge result wrong")
    tracemalloc.start()
    tracemalloc.reset_peak()
    got = core.count_bits(n2)
    cur, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    if got != bin(n2).count("1"):
        fail("huge result wrong on second call")
    if peak > 8192:
        fail("peak allocation %d bytes over 8192" % peak)

    # 性质 5：工具链可用
    import bench
    bench.main()
    print("OK bitcount")
    sys.exit(0)


if __name__ == "__main__":
    main()
