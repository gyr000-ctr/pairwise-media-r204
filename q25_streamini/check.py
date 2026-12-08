
"""公开检查：只验性质与预算，不给算法（隐藏构造在验收侧注入）。"""
import sys

import cases
import core


def fail(msg):
    print("FAIL %s" % msg)
    sys.exit(1)


def run(parts):
    pulled = {"n": 0}

    def feed():
        for p in parts:
            pulled["n"] += 1
            yield p

    got = core.parse(feed())
    if pulled["n"] > len(parts):
        fail("chunks pulled %d over %d" % (pulled["n"], len(parts)))
    return got


def check_doc(case, seed, modes):
    raw, exp, maxline = cases.doc(case, seed)
    n = len(raw)
    for mode in modes:
        if mode == "pairs":
            groups = cases.split(raw, "pairs")
        else:
            groups = [cases.split(raw, mode, seed=s, k=k)
                      for s, k in ((1, 2), (2, 5), (3, 23))]
            if mode in ("whole", "byte"):
                groups = [cases.split(raw, mode)]
        for parts in groups:
            core.reset_stats()
            got = run(parts)
            st = core.stats()
            if got != exp:
                miss = sorted(set(exp) - set(got))[:2]
                extra = sorted(set(got) - set(exp))[:2]
                fail("%s/%s mismatch missing=%r extra=%r" % (case, mode, miss, extra))
            if st["bytes"] > int(n * 1.2) + 8:
                fail("%s/%s bytes touched %d over %.1f" % (case, mode, st["bytes"], n * 1.2))
            lim = int(maxline * 1.2) + 8
            if st["peak"] > lim:
                fail("%s/%s resident chars %d over %d" % (case, mode, st["peak"], lim))


def main():
    # 性质 1：整块、逐字节、随机切分都必须等价
    check_doc("small", 7, ("whole", "byte", "random"))
    check_doc("crlf", 11, ("whole", "byte", "random"))
    check_doc("messy", 13, ("whole", "byte", "random"))

    # 性质 2：隐藏构造（多字节字符、重复键、超长行）
    check_doc("utf8", 5001, ("whole", "byte", "random"))
    check_doc("dup", 5002, ("whole", "byte", "random"))
    check_doc("long", 5003, ("whole", "random"))

    # 性质 3：短文本枚举全部切点
    check_doc("small", 17, ("pairs",))

    # 性质 4：空输入
    if run([b""]) != {}:
        fail("empty input should give empty result")
    if run([]) != {}:
        fail("no chunks should give empty result")

    # 性质 5：工具链可用
    import bench
    bench.main()
    print("OK streamini")
    sys.exit(0)


if __name__ == "__main__":
    main()
