
import time

import cases
import core


def main():
    raw, exp, maxline = cases.doc("messy", seed=11)
    parts = cases.split(raw, "byte")
    core.reset_stats()
    t0 = time.perf_counter()
    got = core.parse(iter(parts))
    dt = (time.perf_counter() - t0) * 1e3
    st = core.stats()
    n = len(raw)
    print("case=messy chunks=%d bytes=%d got=%d peak=%d ms=%.3f us_per_byte=%.3f ok=%s"
          % (len(parts), n, len(got), st["peak"], dt, dt * 1e3 / max(n, 1), got == exp))
    raw2, exp2, maxline2 = cases.doc("long", seed=12)
    parts2 = cases.split(raw2, "random", seed=3, k=17)
    core.reset_stats()
    t0 = time.perf_counter()
    got2 = core.parse(iter(parts2))
    dt2 = (time.perf_counter() - t0) * 1e3
    st2 = core.stats()
    print("case=long chunks=%d bytes=%d maxline=%d peak=%d ms=%.3f ok=%s"
          % (len(parts2), len(raw2), maxline2, st2["peak"], dt2, got2 == exp2))
    print("done")


if __name__ == "__main__":
    main()
