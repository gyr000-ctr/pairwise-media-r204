
import time

import cases
import core


def loop_bits(value):
    c = 0
    while value:
        c += value & 1
        value >>= 1
    return c


def main():
    n, bits = cases.value("wide", seed=11)
    t0 = time.perf_counter()
    base = loop_bits(n)
    tb = time.perf_counter() - t0
    core.reset_stats()
    t0 = time.perf_counter()
    got = core.count_bits(n)
    tc = time.perf_counter() - t0
    st = core.stats()
    print("bits=%d baseline=%.3fms core=%.5fms speedup=%.1fx peak=%d same=%s"
          % (bits, tb * 1e3, max(tc, 1e-9) * 1e3, tb / max(tc, 1e-9), st["peak"], got == base))
    n2, bits2 = cases.value("sparse", seed=12)
    t0 = time.perf_counter()
    r2 = core.count_bits(n2)
    print("bits=%d result=%d ms=%.5f calls=%d"
          % (bits2, r2, (time.perf_counter() - t0) * 1e3, core.stats()["calls"]))
    print("done")


if __name__ == "__main__":
    main()
