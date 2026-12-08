
"""分片输入（运行时按种子生成，含未公开的构造）。"""
import random

#: 公开构造
PUBLIC = ("uniform", "staggered", "ragged")


def shards(case="staggered", seed=7):
    """返回 (分片列表, 计数)。分片里 grads 已按自己的 scale 放大过。"""
    rnd = random.Random(seed)
    if case == "uniform":
        L, scales, counts = 8, [1.0, 1.0, 1.0, 1.0], [4, 4, 4, 4]
    elif case == "staggered":
        L, scales, counts = 12, [1.0, 65536.0, 256.0, 0.5], [5, 3, 7, 2]
    elif case == "ragged":
        L, scales, counts = 5, [3.0, 1.0, 4096.0, 32.0, 1.0], [1, 2, 3, 4, 5]
    elif case == "wide":
        L, scales, counts = 9, [131072.0, 1.0, 7.0, 1024.0], [6, 6, 6, 6]
    elif case == "single":
        L, scales, counts = 4, [8.0], [5]
    elif case == "emptyshard":
        L, scales, counts = 6, [2.0, 1.0, 512.0], [3, 0, 2]
    else:
        raise ValueError(case)
    out = []
    for s, c in zip(scales, counts):
        grads = []
        for _ in range(c):
            grads.append([rnd.uniform(-2.0, 2.0) * s for _ in range(L)])
        out.append({"grads": grads, "scale": s})
    cnt = {"samples": sum(counts), "elem": sum(counts) * L}
    return out, cnt
