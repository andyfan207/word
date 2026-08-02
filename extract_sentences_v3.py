#!/usr/bin/env python3
"""
从《硅谷》中英对照剧本文件中，按输入的英文单词提取所有包含该词（及其词形变化）的例句
（英文原句 + 对应中文翻译，并标注出自第几季第几集）。

默认会自动匹配该词的现在时、过去时、单三、现在分词、过去分词、名词单复数、
形容词比较级/最高级等相关形式（依赖 lemminflect 库），无需分别查询。
输入原形或任意一种形式都可以（如输入 "go" 或输入 "went" 效果相同）。

用法：
    python3 extract_sentences.py <单词> [txt文件路径] [--exact] [--context N] [--compact]

示例：
    python3 extract_sentences.py disrupt          # 自动匹配 disrupt/disrupts/disrupted/disrupting
    python3 extract_sentences.py run               # 自动匹配 run/runs/ran/running
    python3 extract_sentences.py ran                # 输入过去式同样有效，效果同上
    python3 extract_sentences.py disrupt --exact    # 只匹配 "disrupt" 精确形式
    python3 extract_sentences.py having --context 3 # 命中句前后各带3句上下文，逐句对照
    python3 extract_sentences.py having --context 3 --compact  # 同上，但拼接成连续段落，更紧凑
    python3 extract_sentences.py "code" 硅G_中英对照_全季.txt

不带参数运行则进入交互模式，可反复输入单词查询。
"""

import re
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", message=".*dtype.*align.*")

try:
    from lemminflect import getAllInflections, getAllInflectionsOOV, getLemma
    _HAS_LEMMINFLECT = True
except ImportError:
    _HAS_LEMMINFLECT = False

DEFAULT_FILE = "/Users/yianfan/Downloads/硅G_中英对照_全季.txt"


def get_word_forms(word: str):
    """
    给定任意一个英文单词（可以是任意形式，如 ran/went/studies），
    返回它所有相关的词形变化集合，包括：
    - 动词：原形、单三、过去式、现在分词、过去分词
    - 名词：单数、复数（如果适用）
    - 形容词/副词：比较级、最高级（如果适用）
    始终包含用户输入的原词本身。

    若未安装 lemminflect 或该词无法识别，则退化为只返回原词。
    """
    forms = {word}

    if not _HAS_LEMMINFLECT:
        return forms

    for upos in ('VERB', 'NOUN', 'ADJ', 'ADV'):
        # 先尝试把输入词还原为词根（应对输入的是过去式/复数等情况）
        lemmas = getLemma(word, upos=upos) or ()
        for lemma in lemmas:
            forms.add(lemma)
            infl = getAllInflections(lemma, upos=upos)
            for tag, words in infl.items():
                forms.update(words)
        # 也直接对原词做展开（应对输入的本身就是词根的情况）
        infl_direct = getAllInflections(word, upos=upos)
        for tag, words in infl_direct.items():
            forms.update(words)

    return forms


def is_meta(line: str) -> bool:
    """判断是否为页眉/页码等噪声行（非台词内容）。"""
    s = line.strip()
    if not s:
        return True
    if s.startswith("====="):
        return True
    if re.match(r'^Silicon\.Valley\.S\d+E\d+$', s):
        return True
    if s.startswith("公众号"):
        return True
    if re.match(r'^第\s*\d+\s*页\s*共\s*\d+\s*页$', s):
        return True
    return False


def has_chinese(s: str) -> bool:
    return bool(re.search(r'[\u4e00-\u9fff]', s))


def extract_episode_tag(line: str):
    m = re.match(r'^(Silicon\.Valley\.S(\d+)E(\d+))', line.strip())
    if m:
        return m.group(1), int(m.group(2)), int(m.group(3))
    return None


def load_sentence_pairs(path: str):
    """
    解析文件，返回列表 [(episode_tag, english_sentence, chinese_sentence), ...]

    做法：
    1. 逐行读取原始文件，跳过页眉/页码等元数据行，但在遇到剧集标记行时记录当前集数。
    2. 剩余内容行严格按“连续同语言”分组——原文中长句有时被拆成每行一个单词，
       通过把连续的纯英文行合并、连续的纯中文行合并，可以还原完整句子。
    3. 分组后应严格按 英(E) -> 中(C) -> 英(E) -> 中(C) ... 交替，
       将每一对 (E组, C组) 拼接为一句英文+一句中文。
    """
    with open(path, encoding='utf-8') as f:
        raw_lines = [l.rstrip('\n').rstrip() for l in f]

    content_lines = []
    episode_for_line = []
    current_episode = None

    for line in raw_lines:
        tag = extract_episode_tag(line)
        if tag:
            current_episode = tag[0]
        if is_meta(line):
            continue
        content_lines.append(line)
        episode_for_line.append(current_episode)

    # 按连续同语言分组
    labels = ['C' if has_chinese(l) else 'E' for l in content_lines]

    groups = []  # each: (label, [lines], [episodes])
    i = 0
    n = len(content_lines)
    while i < n:
        j = i
        while j < n and labels[j] == labels[i]:
            j += 1
        groups.append((labels[i], content_lines[i:j], episode_for_line[i:j]))
        i = j

    # 按 E,C 配对
    pairs = []
    i = 0
    while i < len(groups) - 1:
        g1 = groups[i]
        g2 = groups[i + 1]
        if g1[0] == 'E' and g2[0] == 'C':
            eng = ' '.join(g1[1]).strip()
            chn = ''.join(g2[1]).strip()  # 中文直接拼接，不加空格
            ep = g1[2][0] if g1[2] else None
            pairs.append((ep, eng, chn))
            i += 2
        else:
            # 意外情况（如连续两组同为E或C，或以C开头），跳过当前组，尽量保持后续对齐
            i += 1

    return pairs


def search_word(pairs, word: str, expand_forms: bool = True):
    """
    在英文例句中查找包含指定单词（及其词形变化，如现在时/过去时/单三/分词等）的例句。
    大小写不敏感，整词匹配。

    返回 [(index_in_pairs, episode, english, chinese, matched_form), ...]
    其中 index_in_pairs 是该句在 pairs 列表中的位置，用于后续提取上下文。
    """
    if expand_forms:
        forms = get_word_forms(word)
    else:
        forms = {word}

    # 按长度从长到短排序，避免短形式抢先命中（一般不影响结果，只影响matched_form展示）
    forms_sorted = sorted(forms, key=len, reverse=True)
    patterns = [(f, re.compile(r'\b' + re.escape(f) + r'\b', re.IGNORECASE)) for f in forms_sorted]

    results = []
    for idx, (ep, eng, chn) in enumerate(pairs):
        for form, pattern in patterns:
            if pattern.search(eng):
                results.append((idx, ep, eng, chn, form))
                break
    return results, forms


def format_results(word, results, pairs, forms=None, context: int = 0, compact: bool = False):
    """
    context: 每条命中结果前后各带多少句上下文（0 表示不带上下文，仅原句）。
    compact: True 时，把窗口内的英文句子拼接成一段连续文本，中文句子拼接成
             另一段连续文本（英文句间用空格分隔，中文句间不加分隔），
             更接近原始台词的连贯语感，但会丢失逐句对照和命中位置标记。
             False（默认）时保持逐句对照格式，并用 >> 标出命中句。
    """
    lines = []
    if forms and len(forms) > 1:
        forms_str = "、".join(sorted(forms))
        lines.append(f"已自动匹配 \"{word}\" 的相关词形：{forms_str}")
    lines.append(f"共找到 {len(results)} 条例句：\n")

    n = len(pairs)
    for i, item in enumerate(results, 1):
        idx, ep, eng, chn, matched_form = item
        form_str = f" ({matched_form})" if matched_form and matched_form.lower() != word.lower() else ""

        if context <= 0:
            ep_str = f"[{ep}] " if ep else ""
            lines.append(f"{i}. {ep_str}{eng}{form_str}")
            lines.append(f"   {chn}")
        elif compact:
            lo = max(0, idx - context)
            hi = min(n, idx + context + 1)
            window = pairs[lo:hi]
            ep_str = f"[{window[0][0]}]" if window[0][0] else ""
            eng_joined = ' '.join(p[1] for p in window)
            chn_joined = ''.join(p[2] for p in window)
            lines.append(f"{i}. {ep_str}{eng_joined}")
            lines.append(f"   {chn_joined}")
        else:
            lines.append(f"{i}. " + "-" * 40)
            lo = max(0, idx - context)
            hi = min(n, idx + context + 1)
            for j in range(lo, hi):
                j_ep, j_eng, j_chn = pairs[j][0], pairs[j][1], pairs[j][2]
                ep_str = f"[{j_ep}] " if j_ep else ""
                marker = ">> " if j == idx else "   "
                extra = form_str if j == idx else ""
                lines.append(f"{marker}{ep_str}{j_eng}{extra}")
                lines.append(f"     {j_chn}")
        lines.append("")
    return '\n'.join(lines)


def main():
    args = sys.argv[1:]

    # 解析 --exact 标志（仅匹配输入的精确词形，不做时态/单复数展开）
    exact = False
    if '--exact' in args:
        exact = True
        args = [a for a in args if a != '--exact']

    # 解析 --context N 标志（每条结果前后各带N句上下文）
    context = 0
    if '--context' in args:
        i = args.index('--context')
        if i + 1 < len(args) and args[i + 1].lstrip('-').isdigit():
            context = int(args[i + 1])
            args = args[:i] + args[i + 2:]
        else:
            print("错误：--context 后需要跟一个整数，例如 --context 3")
            sys.exit(1)

    # 解析 --compact 标志（上下文窗口内的句子拼接为连续段落，而非逐句对照）
    compact = False
    if '--compact' in args:
        compact = True
        args = [a for a in args if a != '--compact']

    if not _HAS_LEMMINFLECT and not exact:
        print("提示：未安装 lemminflect，词形自动展开功能不可用，将只做精确匹配。\n"
              "可运行 `pip install lemminflect --break-system-packages` 后重试以启用该功能。\n")

    if not args:
        # 交互模式
        path = DEFAULT_FILE
        print(f"正在加载文件：{path}")
        pairs = load_sentence_pairs(path)
        print(f"共解析出 {len(pairs)} 组英中对照例句。")
        print("输入单词进行查询，会自动匹配现在时/过去时/单三/分词等词形变化。")
        if context > 0:
            print(f"当前上下文模式：每条结果前后各带 {context} 句。")
        print("输入 exit 或 quit 退出。\n")
        while True:
            try:
                word = input(">>> ").strip()
            except EOFError:
                break
            if not word:
                continue
            if word.lower() in ('exit', 'quit'):
                break
            results, forms = search_word(pairs, word, expand_forms=not exact)
            print(format_results(word, results, pairs, forms, context=context, compact=compact))
            print()
        return

    word = args[0]
    path = args[1] if len(args) > 1 else DEFAULT_FILE

    if not Path(path).exists():
        print(f"错误：找不到文件 {path}")
        sys.exit(1)

    pairs = load_sentence_pairs(path)
    results, forms = search_word(pairs, word, expand_forms=not exact)
    output = format_results(word, results, pairs, forms, context=context, compact=compact)
    print(output)


if __name__ == '__main__':
    main()
