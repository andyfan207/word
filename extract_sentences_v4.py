#!/usr/bin/env python3
"""
按输入的英文单词提取包含该词（及其词形变化）的例句。

支持两类语料：
1. Markdown 英文语料文件或目录：只输出英文例句，目录下的 .md 文件会递归读取。
2. 《硅谷》中英对照剧本：输出英文原句、中文翻译和剧集编号。

使用 --pos 指定词性后，会先将输入还原为原形，再只展开该词性的相关形式：
- verb：原形、单三、过去式、现在分词、过去分词
- noun：单数、复数
- adj/adv：原级、比较级、最高级

输入原形或变形均可（如 go/went --pos verb 的效果相同）。不指定 --pos 时为兼容
旧用法，会合并词典识别到的所有词性，可能混入同形异词性的形式。

用法：
    python3 extract_sentences_v4.py <单词> [语料路径] [--pos 词性] [--limit N]
    python3 extract_sentences_v4.py <单词> [txt文件路径] [--exact] [--context N] [--compact]

示例：
    python3 extract_sentences_v4.py went 合并语料_01-10 --pos verb --limit 20
    python3 extract_sentences_v4.py children 合并语料_01-10 --pos noun
    python3 extract_sentences_v4.py happier 合并语料_01-10 --pos adj
    python3 extract_sentences_v4.py disrupt --exact
    python3 extract_sentences_v4.py having --context 3 --compact

不带参数运行则进入交互模式，可反复输入单词查询。
"""

import argparse
import csv
import json
import re
import sys
import warnings
from collections import defaultdict
from pathlib import Path
from typing import Optional

warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", message=".*dtype.*align.*")

try:
    from lemminflect import getAllInflections, getAllInflectionsOOV, getLemma
    _HAS_LEMMINFLECT = True
except ImportError:
    _HAS_LEMMINFLECT = False

DEFAULT_FILE = "/Users/yianfan/Downloads/硅G_中英对照_全季.txt"
WORD_PATTERN = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)?")
SENTENCE_END_PATTERN = re.compile(r"""[.!?]+(?:["'”’)\]]+)?(?=\s+|$)""")
POS_ALIASES = {
    "verb": "VERB",
    "v": "VERB",
    "noun": "NOUN",
    "n": "NOUN",
    "adj": "ADJ",
    "adjective": "ADJ",
    "adv": "ADV",
    "adverb": "ADV",
}


def normalize_pos(pos: Optional[str]):
    if pos is None:
        return None
    normalized = POS_ALIASES.get(pos.lower())
    if not normalized:
        allowed = ", ".join(sorted(POS_ALIASES))
        raise ValueError(f"不支持的词性 {pos!r}；可选值：{allowed}")
    return normalized


def get_lemma_and_forms(word: str, pos: Optional[str] = None):
    """
    返回 (原形, 词形集合)。指定 pos 时只展开该词性，避免混入同形异词性的
    变化，例如形容词 good 不会错误包含名词复数 goods。

    若未安装 lemminflect 或该词无法识别，则退化为只返回原词。
    """
    word = word.lower()
    forms = {word}
    normalized_pos = normalize_pos(pos)

    if not _HAS_LEMMINFLECT:
        return word, forms

    parts_of_speech = (normalized_pos,) if normalized_pos else (
        "VERB",
        "NOUN",
        "ADJ",
        "ADV",
    )
    lemma_candidates = []
    for upos in parts_of_speech:
        lemmas = getLemma(word, upos=upos) or ()
        for lemma in lemmas:
            infl = getAllInflections(lemma, upos=upos)
            expanded = {
                form.lower()
                for words in infl.values()
                for form in words
                if WORD_PATTERN.fullmatch(form)
            }
            if not expanded or (word not in expanded and word != lemma.lower()):
                continue
            lemma = lemma.lower()
            lemma_candidates.append(lemma)
            forms.add(lemma)
            forms.update(expanded)
            if normalized_pos:
                return lemma, forms

    lemma = lemma_candidates[0] if lemma_candidates else word
    return lemma, forms


def get_word_forms(word: str, pos: Optional[str] = None):
    return get_lemma_and_forms(word, pos)[1]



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


def search_word(
    pairs, word: str, expand_forms: bool = True, pos: Optional[str] = None
):
    """
    在英文例句中查找包含指定单词（及其词形变化，如现在时/过去时/单三/分词等）的例句。
    大小写不敏感，整词匹配。

    返回 [(index_in_pairs, episode, english, chinese, matched_form), ...]
    其中 index_in_pairs 是该句在 pairs 列表中的位置，用于后续提取上下文。
    """
    if expand_forms:
        forms = get_word_forms(word, pos)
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


def parse_csv_forms(value: str):
    forms = []
    for item in value.split(","):
        match = re.fullmatch(r"\s*([A-Za-z-]+)\((\d+)\)\s*", item)
        if not match:
            raise ValueError(f"无法解析词形统计：{item!r}")
        forms.append(match.group(1).lower())
    return forms


def corpus_markdown_files(root: Path):
    if root.is_file():
        files = [root] if root.suffix.lower() == ".md" else []
    else:
        files = sorted(root.rglob("*.md"))
    if not files:
        raise RuntimeError(f"在 {root} 下没有找到 Markdown 语料文件")
    return files


def normalize_markdown_text(text: str):
    content_lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        content_lines.append(re.sub(r"^[-*]\s+", "", stripped))
    return re.sub(r"\s+", " ", " ".join(content_lines)).strip()


def markdown_sentences(path: Path):
    text = normalize_markdown_text(path.read_text(encoding="utf-8-sig"))
    start = 0
    for match in SENTENCE_END_PATTERN.finditer(text):
        segment = text[start : match.end()].strip()
        if segment:
            yield segment
        start = match.end()
    segment = text[start:].strip()
    if segment:
        yield segment


def trim_context(sentence: str, start: int, end: int, max_length: int = 420):
    if len(sentence) <= max_length:
        return sentence
    left = max(0, start - 190)
    right = min(len(sentence), end + 190)
    excerpt = sentence[left:right]
    if left:
        excerpt = "…" + excerpt
    if right < len(sentence):
        excerpt += "…"
    return excerpt


def evenly_spaced(items, limit: int):
    if len(items) <= limit:
        return items
    if limit == 1:
        return [items[len(items) // 2]]
    indexes = {
        round(position * (len(items) - 1) / (limit - 1))
        for position in range(limit)
    }
    return [items[index] for index in sorted(indexes)]


def sample_occurrences(occurrences, forms, maximum: int):
    unique = []
    seen = set()
    for occurrence in occurrences:
        key = (occurrence["source"], occurrence["context"])
        if key not in seen:
            unique.append(occurrence)
            seen.add(key)

    candidates_by_form = []
    for form in forms:
        candidates = [item for item in unique if item["form"] == form]
        candidates_by_form.append(
            evenly_spaced(candidates, min(5, len(candidates)))
        )

    selected = []
    selected_keys = set()
    for sample_index in range(5):
        for candidates in candidates_by_form:
            if sample_index >= len(candidates):
                continue
            item = candidates[sample_index]
            key = (item["source"], item["context"])
            if key not in selected_keys:
                selected.append(item)
                selected_keys.add(key)
            if len(selected) >= maximum:
                break
        if len(selected) >= maximum:
            break

    remaining = [
        item
        for item in unique
        if (item["source"], item["context"]) not in selected_keys
    ]
    for item in evenly_spaced(remaining, max(0, maximum - len(selected))):
        key = (item["source"], item["context"])
        if key not in selected_keys:
            selected.append(item)
            selected_keys.add(key)

    return sorted(
        selected,
        key=lambda item: (item["source"], item["sentence_order"]),
    )[:maximum]


def extract_markdown_occurrences(root: Path, word: str, pos=None, exact=False):
    if exact:
        lemma = word.lower()
        forms = {lemma}
    else:
        lemma, forms = get_lemma_and_forms(word, pos)

    pattern = re.compile(
        r"\b(?:"
        + "|".join(
            sorted((re.escape(form) for form in forms), key=len, reverse=True)
        )
        + r")\b",
        re.IGNORECASE,
    )
    occurrences = []
    for source_path in corpus_markdown_files(root):
        source = source_path.relative_to(root).as_posix() if root.is_dir() else source_path.name
        for sentence_order, sentence in enumerate(
            markdown_sentences(source_path), start=1
        ):
            if not pattern.search(sentence):
                continue
            for match in pattern.finditer(sentence):
                occurrences.append(
                    {
                        "form": match.group(0).lower(),
                        "source": source,
                        "sentence_order": sentence_order,
                        "context": trim_context(
                            sentence, match.start(), match.end()
                        ),
                    }
                )
    return lemma, forms, occurrences


def format_markdown_results(word, lemma, forms, occurrences, limit):
    samples = sample_occurrences(
        occurrences,
        sorted(forms, key=lambda form: (-len(form), form)),
        limit,
    )
    unique_count = len(
        {(item["source"], item["context"]) for item in occurrences}
    )
    lines = [
        f'查询词："{word}"；原形："{lemma}"',
        "匹配词形：" + "、".join(sorted(forms)),
        (
            f"共命中 {len(occurrences)} 次，分布在 {unique_count} 条去重英文片段中；"
            f"展示 {len(samples)} 条："
        ),
        "",
    ]
    for index, sample in enumerate(samples, start=1):
        form_note = (
            f" ({sample['form']})"
            if sample["form"].lower() != lemma.lower()
            else ""
        )
        lines.append(
            f"{index}. [{sample['source']}] {sample['context']}{form_note}"
        )
    return "\n".join(lines)


def batch_extract(args):
    root = Path(args.corpus_root).resolve()
    csv_path = Path(args.batch_csv).resolve()
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    with csv_path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))[args.start_rank - 1 : args.end_rank]

    expected = args.end_rank - args.start_rank + 1
    if len(rows) != expected:
        raise RuntimeError(f"预期读取 {expected} 个词，实际读取 {len(rows)} 个")

    form_to_lemmas = defaultdict(list)
    word_rows = {}
    for rank, row in enumerate(rows, start=args.start_rank):
        lemma = row["词根"].lower()
        forms = parse_csv_forms(row["语料中出现的形式（各变形及词频）"])
        row["_rank"] = rank
        row["_forms"] = forms
        word_rows[lemma] = row
        for form in forms:
            form_to_lemmas[form].append(lemma)

    pattern = re.compile(
        r"\b(?:"
        + "|".join(
            sorted(
                (re.escape(form) for form in form_to_lemmas),
                key=len,
                reverse=True,
            )
        )
        + r")\b",
        re.IGNORECASE,
    )

    occurrences = defaultdict(list)
    for source_path in corpus_markdown_files(root):
        source = source_path.relative_to(root).as_posix()
        for sentence_order, sentence in enumerate(
            markdown_sentences(source_path), start=1
        ):
            for match in pattern.finditer(sentence):
                form = match.group(0).lower()
                for lemma in form_to_lemmas[form]:
                    occurrences[lemma].append(
                        {
                            "form": form,
                            "source": source,
                            "sentence_order": sentence_order,
                            "context": trim_context(
                                sentence, match.start(), match.end()
                            ),
                        }
                    )

    summary_rows = []
    group_count = (len(rows) + args.group_size - 1) // args.group_size
    for group_number in range(1, group_count + 1):
        group_rows = rows[
            (group_number - 1) * args.group_size : group_number * args.group_size
        ]
        payload = []
        for row in group_rows:
            lemma = row["词根"].lower()
            samples = sample_occurrences(
                occurrences[lemma], row["_forms"], args.sample_max
            )
            item = {
                "rank": row["_rank"],
                "lemma": lemma,
                "csv_pos": row["词性"],
                "csv_frequency": int(row["语料频率"]),
                "csv_forms": row["语料中出现的形式（各变形及词频）"],
                "forms": row["_forms"],
                "exact_occurrence_count": len(occurrences[lemma]),
                "sample_count": len(samples),
                "sample_target_min": args.sample_min,
                "sample_target_max": args.sample_max,
                "samples": samples,
            }
            payload.append(item)
            summary_rows.append(
                {
                    "rank": row["_rank"],
                    "lemma": lemma,
                    "csv_frequency": row["语料频率"],
                    "exact_occurrence_count": len(occurrences[lemma]),
                    "sample_count": len(samples),
                    "group": group_number,
                }
            )

        (output_dir / f"group_{group_number:02d}.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    with (output_dir / "summary.tsv").open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "rank",
                "lemma",
                "csv_frequency",
                "exact_occurrence_count",
                "sample_count",
                "group",
            ],
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(summary_rows)

    below_minimum = [
        row for row in summary_rows if int(row["sample_count"]) < args.sample_min
    ]
    print(
        f"已提取 {len(rows)} 个词，生成 {group_count} 组；"
        f"每词最多 {args.sample_max} 条，低于 {args.sample_min} 条的词有 "
        f"{len(below_minimum)} 个。"
    )


def main():
    args = sys.argv[1:]

    if "--batch-csv" in args:
        parser = argparse.ArgumentParser()
        parser.add_argument("--batch-csv", required=True)
        parser.add_argument("--start-rank", type=int, required=True)
        parser.add_argument("--end-rank", type=int, required=True)
        parser.add_argument("--corpus-root", required=True)
        parser.add_argument("--output-dir", required=True)
        parser.add_argument("--group-size", type=int, default=17)
        parser.add_argument("--sample-min", type=int, default=20)
        parser.add_argument("--sample-max", type=int, default=40)
        batch_args = parser.parse_args(args)
        if (
            batch_args.start_rank < 1
            or batch_args.end_rank < batch_args.start_rank
            or batch_args.group_size < 1
            or batch_args.sample_min < 1
            or batch_args.sample_max < batch_args.sample_min
        ):
            parser.error("排名、分组大小和样本范围参数无效")
        batch_extract(batch_args)
        return

    parser = argparse.ArgumentParser()
    parser.add_argument("word", nargs="?")
    parser.add_argument("path", nargs="?", default=DEFAULT_FILE)
    parser.add_argument(
        "--pos",
        help="限定词性：verb/v、noun/n、adj/adjective、adv/adverb",
    )
    parser.add_argument("--exact", action="store_true", help="只匹配输入词形")
    parser.add_argument("--context", type=int, default=0)
    parser.add_argument("--compact", action="store_true")
    parser.add_argument(
        "--limit",
        type=int,
        default=40,
        help="Markdown 大语料最多展示多少条英文例句（默认 40）",
    )
    parsed = parser.parse_args(args)
    if parsed.context < 0 or parsed.limit < 1:
        parser.error("--context 不能小于 0，--limit 必须大于 0")
    try:
        normalize_pos(parsed.pos)
    except ValueError as exc:
        parser.error(str(exc))

    if not _HAS_LEMMINFLECT and not parsed.exact:
        print("提示：未安装 lemminflect，词形自动展开功能不可用，将只做精确匹配。\n"
              "可运行 `pip install lemminflect --break-system-packages` 后重试以启用该功能。\n")

    if not parsed.word:
        # 交互模式
        path = parsed.path
        print(f"正在加载文件：{path}")
        pairs = load_sentence_pairs(path)
        print(f"共解析出 {len(pairs)} 组英中对照例句。")
        print("输入单词进行查询，会自动匹配现在时/过去时/单三/分词等词形变化。")
        if parsed.context > 0:
            print(f"当前上下文模式：每条结果前后各带 {parsed.context} 句。")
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
            results, forms = search_word(
                pairs,
                word,
                expand_forms=not parsed.exact,
                pos=parsed.pos,
            )
            print(
                format_results(
                    word,
                    results,
                    pairs,
                    forms,
                    context=parsed.context,
                    compact=parsed.compact,
                )
            )
            print()
        return

    word = parsed.word
    path = Path(parsed.path)

    if not path.exists():
        print(f"错误：找不到文件 {path}")
        sys.exit(1)

    if path.is_dir() or path.suffix.lower() == ".md":
        if parsed.context or parsed.compact:
            parser.error("Markdown 大语料模式不支持 --context/--compact")
        lemma, forms, occurrences = extract_markdown_occurrences(
            path,
            word,
            pos=parsed.pos,
            exact=parsed.exact,
        )
        output = format_markdown_results(
            word,
            lemma,
            forms,
            occurrences,
            parsed.limit,
        )
        print(output)
        return

    pairs = load_sentence_pairs(str(path))
    results, forms = search_word(
        pairs,
        word,
        expand_forms=not parsed.exact,
        pos=parsed.pos,
    )
    output = format_results(
        word,
        results,
        pairs,
        forms,
        context=parsed.context,
        compact=parsed.compact,
    )
    print(output)


if __name__ == '__main__':
    main()
