
"""整数位统计（现象：逐位检查在十万位量级上很慢，驻留随规模上涨）。"""

_STATS = {"calls": 0, "peak": 0}


def reset_stats():
    _STATS["calls"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def count_bits(value):
    """返回 value 的二进制表示里 1 的个数（value 为非负整数）。"""
    raise NotImplementedError
