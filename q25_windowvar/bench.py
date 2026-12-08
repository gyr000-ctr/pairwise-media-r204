
import time

import cases
import core


def main():
    it, cnt, w = cases.stream("drift", seed=11)
    core.reset_stats()
    t0 = time.perf_counter()
    series = core.window_variance(it, w)
    dt = (time.perf_counter() - t0) * 1e3
    st = core.stats()
    n = cnt["n"]
    print("case=drift n=%d w=%d windows=%d steps=%d peak=%d ms=%.3f us_per_step=%.2f"
          % (n, w, len(series), st["steps"], st["peak"], dt, dt * 1e3 / max(n, 1)))
    it2, cnt2, w2 = cases.stream("burst", seed=13)
    core.reset_stats()
    t0 = time.perf_counter()
    s2 = core.window_variance(it2, w2)
    dt2 = (time.perf_counter() - t0) * 1e3
    st2 = core.stats()
    print("case=burst w=%d windows=%d peak=%d ms=%.3f last=%.9f"
          % (w2, len(s2), st2["peak"], dt2, s2[-1] if s2 else 0.0))
    print("done")


if __name__ == "__main__":
    main()
