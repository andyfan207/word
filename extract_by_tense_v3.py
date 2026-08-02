#!/usr/bin/env python3
"""
从《硅谷》中英对照剧本文件中，按指定的英语时态（一般现在时/一般过去时/
现在进行时/过去进行时/现在完成时/过去完成时/一般将来时/将来进行时/
将来完成时/现在完成进行时/过去完成进行时/将来完成进行时）提取例句。

原理：
用 spaCy 对每句英文台词做词性标注和依存句法分析，找到每个主动词(VERB)
及其助动词链(aux/auxpass)，根据助动词组合 + 主动词形态(VBP/VBZ/VBD/VBG/VBN/VB)
判断该动词短语所处的时态。一句话可能包含多个从句、对应多个时态，
只要其中任意一个从句匹配目标时态，该句就会被提取出来（并标注具体是
哪个动词短语命中的）。

注意：
- 只覆盖12种"限定时态"（不含情态动词 would/could/can/should 等构成的谓语，
  这些不属于严格意义上的"时态"，而是"语气/情态"，暂不归类）。
- 判断依据统计规则，绝大多数英语教学中的典型例句都能正确识别，
  但少数复杂或省略结构的句子可能识别不准，仅供学习参考，不保证100%准确。

依赖：
    pip install spacy
    python3 -m spacy download en_core_web_sm
  （如果 spacy 官方下载地址无法访问，可尝试:
    pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl ）

用法：
    python3 extract_by_tense.py <时态名称> [txt文件路径] [--context N] [--compact]

支持的时态名称（中文，也支持英文简写，见 TENSE_ALIASES）：
    一般现在时 一般过去时 一般将来时
    现在进行时 过去进行时 将来进行时
    现在完成时 过去完成时 将来完成时
    现在完成进行时 过去完成进行时 将来完成进行时

示例：
    python3 extract_by_tense.py 一般过去时
    python3 extract_by_tense.py 现在完成时
    python3 extract_by_tense.py present_simple
    python3 extract_by_tense.py 过去完成时 --context 3            # 逐句对照上下文
    python3 extract_by_tense.py 过去完成时 --context 3 --compact  # 拼接成连续段落，更紧凑

不带参数运行则进入交互模式。
"""

import re
import sys
from pathlib import Path

DEFAULT_FILE = "/Users/yianfan/Downloads/硅G_中英对照_全季.txt"

TENSE_NAMES = [
    "一般现在时", "一般过去时", "一般将来时",
    "现在进行时", "过去进行时", "将来进行时",
    "现在完成时", "过去完成时", "将来完成时",
    "现在完成进行时", "过去完成进行时", "将来完成进行时",
]

TENSE_ALIASES = {
    "present_simple": "一般现在时", "simple_present": "一般现在时",
    "past_simple": "一般过去时", "simple_past": "一般过去时",
    "future_simple": "一般将来时", "simple_future": "一般将来时",
    "present_continuous": "现在进行时", "present_progressive": "现在进行时",
    "past_continuous": "过去进行时", "past_progressive": "过去进行时",
    "future_continuous": "将来进行时", "future_progressive": "将来进行时",
    "present_perfect": "现在完成时",
    "past_perfect": "过去完成时",
    "future_perfect": "将来完成时",
    "present_perfect_continuous": "现在完成进行时",
    "past_perfect_continuous": "过去完成进行时",
    "future_perfect_continuous": "将来完成进行时",
}


# ---------- 复用《硅谷》台词文件解析逻辑 ----------

def is_meta(line: str) -> bool:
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
        return m.group(1)
    return None


def load_sentence_pairs(path: str):
    with open(path, encoding='utf-8') as f:
        raw_lines = [l.rstrip('\n').rstrip() for l in f]

    content_lines = []
    episode_for_line = []
    current_episode = None

    for line in raw_lines:
        tag = extract_episode_tag(line)
        if tag:
            current_episode = tag
        if is_meta(line):
            continue
        content_lines.append(line)
        episode_for_line.append(current_episode)

    labels = ['C' if has_chinese(l) else 'E' for l in content_lines]

    groups = []
    i = 0
    n = len(content_lines)
    while i < n:
        j = i
        while j < n and labels[j] == labels[i]:
            j += 1
        groups.append((labels[i], content_lines[i:j], episode_for_line[i:j]))
        i = j

    pairs = []
    i = 0
    while i < len(groups) - 1:
        g1 = groups[i]
        g2 = groups[i + 1]
        if g1[0] == 'E' and g2[0] == 'C':
            eng = ' '.join(g1[1]).strip()
            chn = ''.join(g2[1]).strip()
            ep = g1[2][0] if g1[2] else None
            pairs.append((ep, eng, chn))
            i += 2
        else:
            i += 1

    return pairs


# ---------- 时态判断 ----------

def classify_tense(main_tag: str, auxs):
    """
    main_tag: 主动词的 Penn Treebank tag（VB/VBP/VBZ/VBD/VBG/VBN）
    auxs: [(aux_text_lower, aux_tag), ...] 按位置排序的助动词链
    返回中文时态名，或 None（不属于12种限定时态之一，如含 would/could 等情态动词）
    """
    aux_tags = [a[1] for a in auxs]
    aux_texts = [a[0] for a in auxs]

    has_modal = 'MD' in aux_tags
    has_have = any(t in ('have', 'has', 'had') for t in aux_texts)
    has_be_prog = main_tag == 'VBG'
    has_been = 'been' in aux_texts

    if has_modal:
        modal = next((t for t, g in zip(aux_texts, aux_tags) if g == 'MD'), '')
        if modal not in ('will', 'shall'):
            return None  # would/could/can/should/must 等，属于情态语气，不归入时态
        if has_have and has_been and has_be_prog:
            return "将来完成进行时"
        if has_have and main_tag == 'VBN' and not has_been:
            return "将来完成时"
        if has_be_prog and not has_have:
            return "将来进行时"
        if main_tag == 'VB' and not has_have and not has_be_prog:
            return "一般将来时"
        return None

    if has_have and has_been and has_be_prog:
        return "过去完成进行时" if 'had' in aux_texts else "现在完成进行时"

    if has_have and main_tag == 'VBN' and not has_be_prog:
        return "过去完成时" if 'had' in aux_texts else "现在完成时"

    if has_be_prog and not has_have:
        if any(t in ('was', 'were') for t in aux_texts):
            return "过去进行时"
        if any(t in ('am', 'is', 'are') for t in aux_texts):
            return "现在进行时"
        return None

    if not auxs:
        if main_tag in ('VBP', 'VBZ'):
            return "一般现在时"
        if main_tag == 'VBD':
            return "一般过去时"

    return None


def get_tenses_with_span(doc):
    """
    返回 [(tense_name, verb_phrase_text), ...]，即句子里每个匹配到限定时态的
    动词短语及其对应时态名（用于在结果中标注具体是哪个短语命中）。
    """
    results = []
    for tok in doc:
        if tok.pos_ == "VERB":
            auxs_toks = sorted(
                [c for c in tok.children if c.dep_ in ("aux", "auxpass")],
                key=lambda x: x.i
            )
            auxs = [(a.text.lower(), a.tag_) for a in auxs_toks]
            tense = classify_tense(tok.tag_, auxs)
            if tense:
                span_toks = sorted(auxs_toks + [tok], key=lambda x: x.i)
                phrase = ' '.join(t.text for t in span_toks)
                results.append((tense, phrase))
    return results


def load_spacy():
    try:
        import spacy
    except ImportError:
        print("错误：未安装 spacy。请运行：pip install spacy")
        print("然后运行：python3 -m spacy download en_core_web_sm")
        sys.exit(1)
    try:
        nlp = spacy.load("en_core_web_sm", disable=["ner", "lemmatizer"])
    except OSError:
        print("错误：未找到 spacy 英语模型 en_core_web_sm。请运行：")
        print("    python3 -m spacy download en_core_web_sm")
        print("如官方地址无法访问，可尝试：")
        print("    pip install https://github.com/explosion/spacy-models/releases/download/"
              "en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl")
        sys.exit(1)
    return nlp


def search_tense(pairs, tense_name: str, nlp, batch_size=300):
    """
    对所有例句做批量 NLP 处理，找出匹配目标时态的句子。
    返回 [(index_in_pairs, episode, english, chinese, matched_phrase), ...]
    其中 index_in_pairs 是该句在 pairs 列表中的位置，用于后续提取上下文。
    """
    english_sentences = [p[1] for p in pairs]
    results = []
    for idx, ((ep, eng, chn), doc) in enumerate(zip(pairs, nlp.pipe(english_sentences, batch_size=batch_size))):
        tenses = get_tenses_with_span(doc)
        matched = [phrase for t, phrase in tenses if t == tense_name]
        if matched:
            results.append((idx, ep, eng, chn, matched[0]))
    return results


def format_results(tense_name, results, pairs, context: int = 0, compact: bool = False):
    """
    context: 每条命中结果前后各带多少句上下文（0 表示不带上下文，仅原句）。
    compact: True 时，把窗口内的英文句子拼接成一段连续文本，中文句子拼接成
             另一段连续文本，更接近原始台词的连贯语感，但会丢失逐句对照
             和命中位置/匹配短语标记。
    """
    lines = [f"共找到 {len(results)} 条 \"{tense_name}\" 的例句：\n"]
    n = len(pairs)

    for i, (idx, ep, eng, chn, phrase) in enumerate(results, 1):
        if context <= 0:
            ep_str = f"[{ep}] " if ep else ""
            lines.append(f"{i}. {ep_str}{eng}  【{phrase}】")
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
                extra = f"  【{phrase}】" if j == idx else ""
                lines.append(f"{marker}{ep_str}{j_eng}{extra}")
                lines.append(f"     {j_chn}")
        lines.append("")
    return '\n'.join(lines)


def normalize_tense_name(name: str):
    name = name.strip()
    if name in TENSE_NAMES:
        return name
    key = name.lower().replace(' ', '_').replace('-', '_')
    if key in TENSE_ALIASES:
        return TENSE_ALIASES[key]
    return None


def main():
    args = sys.argv[1:]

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

    if not args:
        print("支持的时态：", "、".join(TENSE_NAMES))
        path = DEFAULT_FILE
        print(f"正在加载文件：{path}")
        pairs = load_sentence_pairs(path)
        print(f"共解析出 {len(pairs)} 组英中对照例句。")
        print("正在加载 spaCy 模型（首次加载较慢，请稍候）...")
        nlp = load_spacy()
        if context > 0:
            print(f"当前上下文模式：每条结果前后各带 {context} 句。")
        print("加载完成。输入时态名称进行查询（输入 exit 或 quit 退出）：\n")
        while True:
            try:
                name = input(">>> ").strip()
            except EOFError:
                break
            if not name:
                continue
            if name.lower() in ('exit', 'quit'):
                break
            tense = normalize_tense_name(name)
            if not tense:
                print(f"无法识别的时态名称：{name}")
                print("支持的时态：", "、".join(TENSE_NAMES))
                continue
            results = search_tense(pairs, tense, nlp)
            print(format_results(tense, results, pairs, context=context, compact=compact))
            print()
        return

    name = args[0]
    path = args[1] if len(args) > 1 else DEFAULT_FILE

    tense = normalize_tense_name(name)
    if not tense:
        print(f"无法识别的时态名称：{name}")
        print("支持的时态：", "、".join(TENSE_NAMES))
        sys.exit(1)

    if not Path(path).exists():
        print(f"错误：找不到文件 {path}")
        sys.exit(1)

    pairs = load_sentence_pairs(path)
    nlp = load_spacy()
    results = search_tense(pairs, tense, nlp)
    print(format_results(tense, results, pairs, context=context, compact=compact))


if __name__ == '__main__':
    main()
