
"""整数输入（运行时按种子生成，含未公开的构造）。"""
import random

#: 公开构造
PUBLIC = ("small", "wide", "sparse")


def value(case="wide", seed=7):
    """返回 (整数, 位数)。"""
    rnd = random.Random(seed)
    if case == "small":
        n = rnd.getrandbits(64)
    elif case == "wide":
        n = rnd.getrandbits(32768) | (1 << 32767)
    elif case == "sparse":
        n = (1 << 99991) | (1 << 50000) | rnd.getrandbits(8)
    elif case == "allones":
        n = (1 << 16384) - 1
    elif case == "huge":
        n = rnd.getrandbits(1000003) | 1
    elif case == "zero":
        n = 0
    else:
        raise ValueError(case)
    return n, n.bit_length()
