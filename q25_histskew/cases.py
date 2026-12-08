
"""样本输入（运行时按种子生成，含未公开的构造）。"""
import random

#: 公开构造
PUBLIC = ("dense", "plateau", "skewed", "tiny")


def sample(case="dense", seed=7):
    """返回 (一次性样本流, 计数)。计数里 n 是样本总数，reads 是已经取出的个数。"""
    rnd = random.Random(seed)
    if case == "dense":
        vals = [rnd.gauss(0.0, 1.0) for _ in range(400)]
    elif case == "plateau":
        vals = [1.0] * 300 + [5.0] * 90 + [9.0] * 10
        rnd.shuffle(vals)
    elif case == "skewed":
        vals = [rnd.expovariate(3.0) for _ in range(600)]
    elif case == "tiny":
        vals = [2.0]
    elif case == "spread":
        vals = [rnd.uniform(-1e6, 1e6) for _ in range(800)]
    elif case == "dup":
        vals = [float(rnd.randint(0, 5)) for _ in range(700)]
    elif case == "flat":
        vals = [-3.5] * 500
    else:
        raise ValueError(case)
    cnt = {"n": len(vals), "reads": 0}

    def gen():
        for v in vals:
            cnt["reads"] += 1
            yield v

    return gen(), cnt
