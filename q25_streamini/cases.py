
"""文本输入（运行时按种子生成，含未公开的构造）与切分方式。"""
import random

#: 公开构造
PUBLIC = ("small", "crlf", "messy")


def doc(case="small", seed=7):
    """返回 (字节串, 期望的 {(段名, 键): 值}, 最长一行字符数)。"""
    rnd = random.Random(seed)
    exp = {}
    lines = []

    def head(name):
        lines.append("[%s]" % name)

    def put(section, key, value, style="tight"):
        if style == "tight":
            lines.append("%s=%s" % (key, value))
        elif style == "spaced":
            lines.append("   %s   =   %s   " % (key, value))
        elif style == "keyonly":
            lines.append("%s = " % key)
            value = ""
        elif style == "noeq":
            lines.append("%s   %s" % (key, value))
            return
        exp[(section, key.strip())] = value.strip()

    joiner = "\n"
    tail = "\n"
    if case == "small":
        head("net")
        put("net", "host", "127.0.0.1")
        put("net", "port", "8080", "spaced")
        lines.append("")
        lines.append("# 整块注释")
        head("paths")
        put("paths", "root", "/srv/data")
        put("paths", "url", "http://h/a=b")
    elif case == "crlf":
        head("net")
        put("net", "host", "10.0.0.7")
        put("net", "port", "9090")
        put("net", "mode", "fast", "spaced")
        lines.append("")
        head("limit")
        put("limit", "max", "64")
        joiner = "\r\n"
        tail = ""
    elif case == "messy":
        put("", "global_a", "1")
        head("a")
        put("a", "k", "v1")
        lines.append("; 分号注释")
        put("a", "k", "v2")
        put("a", "empty", "")
        put("a", "keyonly", "", "keyonly")
        lines.append("   ")
        head("b")
        put("b", "eq", "x=y=z")
        tail = ""
    elif case == "utf8":
        head("网络")
        put("网络", "地址", "192.168.1.20")
        put("网络", "备注", "主入口")
        head("日志")
        put("日志", "目录", "/var/log/测试")
    elif case == "dup":
        head("d")
        for i in range(40):
            put("d", "k%d" % (i % 6), "v%d" % i)
        put("d", "k0", "final")
    elif case == "long":
        head("l")
        put("l", "keys", "-".join("k%d" % i for i in range(120)))
        put("l", "blob", "x" * 4000)
        put("l", "tail", "end")
    elif case == "empty":
        return b"", {}, 0
    else:
        raise ValueError(case)
    text = joiner.join(lines) + tail
    raw = text.encode("utf-8")
    maxline = max([len(s) for s in text.split("\n")] + [0])
    return raw, exp, maxline


def split(data, mode="byte", seed=7, k=2):
    """把字节串切成片段列表。"""
    n = len(data)
    if mode == "whole":
        return [data]
    if mode == "byte":
        return [data[i:i + 1] for i in range(n)] or [data]
    if mode == "random":
        rnd = random.Random(seed)
        cuts = sorted(rnd.sample(range(1, n), min(k, max(n - 1, 0)))) if n > 1 else []
        out = []
        prev = 0
        for c in cuts:
            out.append(data[prev:c])
            prev = c
        out.append(data[prev:])
        return out
    if mode == "pairs":
        out = []
        for i in range(n):
            for j in range(i + 1, n + 1):
                out.append([data[:i], data[i:j], data[j:]])
        return out
    raise ValueError(mode)
