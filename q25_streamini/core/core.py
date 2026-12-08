
"""流式配置解析（现象：按网络分片喂进来时键名被截断、值尾部丢失）。

设计要点
========
1. 字节只顺序过一遍：for 循环里每个片段只交给增量 UTF-8 解码器一次，
   不缓存原始字节、不回退、不重复扫描历史片段。
2. 任意切分：UTF-8 多字节字符可能被切在片段边界，codecs 的增量解码器
   在内部暂存不完整的尾字节，凑齐后才吐出字符，逐字节喂也与整块等价。
3. 行状态机：解析器跨片段只保留"当前未结束的一行"字符，遇到 \\n 才
   落地一条记录，因此驻留字符数的上界就是最长一行的长度。
4. 指标：bytes 按实际喂入片段长度累加（等于文本总字节数）；peak 记录
   行缓冲达到过的最大字符数（等于最长一行的字符数）。
"""
import codecs

_STATS = {"bytes": 0, "peak": 0}


def reset_stats():
    _STATS["bytes"] = 0
    _STATS["peak"] = 0


def stats():
    return dict(_STATS)


def parse(chunks):
    """chunks: 可迭代的字节片段（任意切分，允许空片段/空可迭代）。

    返回 {(段名, 键): 值}；首个段名之前的条目归入空段名 ""。
    同一份字节只顺序消费一遍：每个片段仅被 for 循环取出一次。
    """
    decoder = codecs.getincrementaldecoder("utf-8")()
    result = {}
    section = ""
    line = ""
    peak = 0

    def emit(full):
        # 仅在整行凑齐时调用一次；空白行、注释行不产生记录
        nonlocal section
        s = full.strip()
        if not s or s[0] == "#" or s[0] == ";":
            return
        if s[0] == "[" and s[-1] == "]":
            # 方括号包起来的整行是段名
            section = s[1:-1].strip()
            return
        eq = s.find("=")
        if eq < 0:
            # 不含等号的整行不是键值条目，忽略
            return
        # 等号只切一次，键/值两端空白去掉
        key = s[:eq].strip()
        value = s[eq + 1:].strip()
        result[(section, key)] = value  # 重复键以后出现的为准

    def consume(text):
        # 单片段内按 \n 顺序切分；每个字符只会被划入一次切片
        nonlocal line, peak
        start = 0
        while True:
            nl = text.find("\n", start)
            if nl < 0:
                line += text[start:]
                return
            line += text[start:nl]
            if len(line) > peak:
                peak = len(line)
            emit(line)
            line = ""
            start = nl + 1

    for chunk in chunks:
        _STATS["bytes"] += len(chunk)
        consume(decoder.decode(chunk))
    # final=True：若结尾停在不完整的 UTF-8 序列上会抛 UnicodeDecodeError
    consume(decoder.decode(b"", final=True))
    if line:
        # 最后一行可以没有换行
        if len(line) > peak:
            peak = len(line)
        emit(line)

    if peak > _STATS["peak"]:
        _STATS["peak"] = peak
    return result
