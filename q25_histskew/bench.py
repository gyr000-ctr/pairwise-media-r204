
import time

import cases
import core


def main():
    it, cnt = cases.sample("skewed", seed=11)
    core.reset_stats()
    t0 = time.perf_counter()
    q = core.quantiles(it, [0.1, 0.5, 0.9], 64)
    dt = (time.perf_counter() - t0) * 1e3
    st = core.stats()
    print("case=skewed n=%d reads=%d peak=%d ms=%.3f q50=%.6f"
          % (cnt["n"], cnt["reads"], st["peak"], dt, q[1]))
    for b in (16, 4096):
        it2, cnt2 = cases.sample("dense", seed=12)
        r = core.quantiles(it2, [0.5], b)
        print("bins=%-5d reads=%d q50=%.9f" % (b, cnt2["reads"], r[0]))
    print("done")


if __name__ == "__main__":
    main()
