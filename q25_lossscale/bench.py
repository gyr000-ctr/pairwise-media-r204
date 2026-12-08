
import time

import cases
import core


def main():
    workers, cnt = cases.shards("ragged", seed=11)
    core.reset_stats()
    t0 = time.perf_counter()
    for _ in range(200):
        core.reduce_step(workers)
    dt = (time.perf_counter() - t0) / 200 * 1e3
    st = core.stats()
    print("case=ragged samples=%d elems=%d adds=%d peak=%d ms=%.4f"
          % (cnt["samples"], cnt["elem"], st["adds"], st["peak"], dt))
    w2, c2 = cases.shards("staggered", seed=12)
    t0 = time.perf_counter()
    g = core.reduce_step(w2)
    print("staggered elems=%d ms=%.4f g0=%.9f"
          % (c2["elem"], (time.perf_counter() - t0) * 1e3, g[0]))
    print("done")


if __name__ == "__main__":
    main()
