
"""流式配置解析（现象：按网络分片喂进来时键名被截断、值尾部丢失）。"""

_STATS = {"bytes": 0, "peak": 0}


def reset_stats():
    _STATS["bytes"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def parse(chunks):
    """chunks: 可迭代的字节片段（任意切分）。返回 {(段名, 键): 值}。"""
    raise NotImplementedError
