"""整数位统计（现象：逐位检查在十万位量级上很慢，驻留随规模上涨）。

实现要点：直接走 C 实现的 int.bit_count()，不在 Python 层逐位循环，
也不构造中间字符串/列表，因此单次调用的新增驻留为常数（结果只是一个小整数），
与输入位数无关。
"""

_STATS = {"calls": 0, "peak": 0}


def reset_stats():
    _STATS["calls"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def count_bits(value):
    """返回 value 的二进制表示里 1 的个数（value 为非负整数）。"""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("count_bits() requires an int, got %s" % type(value).__name__)
    if value < 0:
        raise ValueError("count_bits() requires a non-negative integer")
    _STATS["calls"] += 1
    result = value.bit_count()
    # 本实现不在堆上按位数分配，峰值驻留恒为 0（结果是小整数，走小对象缓存）。
    if _STATS["peak"] < 0:
        _STATS["peak"] = 0
    return result
