
"""样本输入（运行时按种子生成，含未公开的构造）。"""
import random

#: 公开构造
PUBLIC = ("drift", "burst", "step")


def stream(case="drift", seed=7, w=None):
    """返回 (一次性样本流, 计数, 窗口长度)。"""
    rnd = random.Random(seed)
    if case == "drift":
        n, ww, base, sigma, step = 1500, 64, 0.0, 0.3, 0.02
    elif case == "burst":
        n, ww, base, sigma, step = 1200, 96, 2.0, 1.0, 0.0
    elif case == "step":
        n, ww, base, sigma, step = 900, 48, 0.0, 0.2, 0.0
    elif case == "offset":
        n, ww, base, sigma, step = 900, 32, 1e9, 1e-3, 0.0
    elif case == "integer":
        n, ww, base, sigma, step = 800, 16, 0.0, 0.0, 0.0
    elif case == "long":
        n, ww, base, sigma, step = 2000, 128, -5.0, 0.5, 0.001
    else:
        raise ValueError(case)
    vals = []
    cur = base
    for i in range(n):
        if case == "integer":
            vals.append(float((i // 7) % 5))
        elif case == "burst":
            top = 4.0 if (i // 60) % 2 else 0.0
            vals.append(rnd.gauss(base + top, sigma))
        elif case == "step":
            lvl = 1.0 if (i // 150) % 2 else -1.0
            vals.append(lvl + rnd.gauss(0.0, sigma))
        else:
            cur += rnd.gauss(0.0, step)
            vals.append(cur + rnd.gauss(0.0, sigma))
    if w is not None:
        ww = w
    cnt = {"n": len(vals), "reads": 0}

    def gen():
        for v in vals:
            cnt["reads"] += 1
            yield v

    return gen(), cnt, ww
