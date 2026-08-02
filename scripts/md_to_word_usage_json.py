#!/usr/bin/env python3
"""
把手写/早期批次生成的"单词用法总结" md 文件（如 名词/单词用法/point.md）逆向解析成
word_usage_json_to_output.py 用的 JSON schema，用于把老的 30 个词补进新的 JSON 流水线。

纯格式解析，不改写任何内容——例句、短语、说明文字原样保留。

前提：md 必须是 4 个固定二级标题（语法特性/核心本源含义/按语义分类/固定搭配速查表），
按语义分类下用 "### N. 标题" 或 "### N. 标题——典型结构" 起头，例句用 "- en / zh" 或
"- phrase：en / zh" 起头（若 phrase 或 en 内部含有 " / "，取最后一个 " / " 作为
en/zh 的分界，符合 word_usage_json_to_output.py 里 render_example 的编码规则）。

用法：
    python3 md_to_word_usage_json.py <md目录或单个md文件> --out-dir <json输出目录>
    python3 md_to_word_usage_json.py <md目录或单个md文件> --verify   # 只解析+反渲染对比，不写文件
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from word_usage_json_to_output import render_md  # noqa: E402

TITLE_RE = re.compile(r"^#\s*(.+?)\s*用法总结")
HEADING_RE = re.compile(r"^##\s*(.+?)\s*$")
CATEGORY_HEADING_RE = re.compile(r"^###\s*(\d+)\.\s*(.+?)\s*$")
TABLE_ROW_RE = re.compile(r"^\|(.+)\|\s*$")
EXPECTED_HEADINGS = ["语法特性", "核心本源含义", "按语义分类", "固定搭配速查表"]


def split_sections(lines):
    """按 4 个固定 ## 标题切块，返回 {标题: [内容行...]}。"""
    idx = {}
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if m and m.group(1) in EXPECTED_HEADINGS:
            idx[m.group(1)] = i
    missing = [h for h in EXPECTED_HEADINGS if h not in idx]
    if missing:
        raise ValueError(f"缺少标题：{missing}")

    ordered = sorted(idx.items(), key=lambda kv: kv[1])
    sections = {}
    for j, (heading, start) in enumerate(ordered):
        end = ordered[j + 1][1] if j + 1 < len(ordered) else len(lines)
        sections[heading] = lines[start + 1:end]
    return sections


def block_text(lines):
    text = "\n".join(lines).strip("\n")
    return text.strip()


def guess_countability(text):
    has_uncountable = "不可数" in text
    has_countable = re.search(r"(?<!不)可数", text) is not None
    if has_countable and has_uncountable:
        return "两者皆有"
    if has_uncountable:
        return "不可数"
    if has_countable:
        return "可数"
    return "样本不足未判定"


def parse_example_line(line: str):
    assert line.startswith("- ")
    rest = line[2:]
    if " / " in rest:
        head, _, zh = rest.rpartition(" / ")
    else:
        head, zh = rest, ""
    phrase = None
    if "：" in head:
        phrase, _, en = head.partition("：")
    else:
        en = head
    ex = {"en": en, "zh": zh}
    if phrase is not None:
        ex["phrase"] = phrase
    return ex


def parse_categories(lines):
    # 找到每个 "### N. ..." 的起始行号
    starts = [i for i, l in enumerate(lines) if CATEGORY_HEADING_RE.match(l)]
    categories = []
    for j, start in enumerate(starts):
        end = starts[j + 1] if j + 1 < len(starts) else len(lines)
        m = CATEGORY_HEADING_RE.match(lines[start])
        title_part = m.group(2)
        if "——" in title_part:
            title, structure = title_part.split("——", 1)
        else:
            title, structure = title_part, ""

        body = lines[start + 1:end]
        note_lines, examples = [], []
        for line in body:
            s = line.strip()
            if not s:
                continue
            if s.startswith("- "):
                examples.append(parse_example_line(s))
            else:
                note_lines.append(s)

        cat = {"title": title.strip(), "structure": structure.strip(), "examples": examples}
        if note_lines:
            cat["note"] = "\n".join(note_lines)
        categories.append(cat)
    return categories


def parse_collocations_and_note(lines):
    collocations = []
    trailing = []
    in_table = True
    for line in lines:
        m = TABLE_ROW_RE.match(line.strip())
        if m:
            cells = [c.strip() for c in m.group(1).split("|")]
            if cells[0] in ("短语",) or set(cells[0]) <= set("-"):
                continue  # 表头 / 分隔行
            if len(cells) >= 2:
                collocations.append({"phrase": cells[0], "meaning": cells[1]})
            in_table = True
        elif line.strip():
            s = line.strip()
            if s.startswith(">"):
                s = s[1:].strip()  # 去掉 blockquote 的 "> " 前缀
            trailing.append(s)
            in_table = False
        # 空行忽略，不改变 in_table 状态

    sample_note = None
    if trailing:
        text = "\n".join(trailing).strip()
        text = re.sub(r"^\*+|\*+$", "", text).strip()  # 去掉包裹的 *斜体*
        text = re.sub(r"^说明[：:]\s*", "", text)
        sample_note = text
    return collocations, sample_note


def parse_md(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8").splitlines()
    title_match = next((TITLE_RE.match(l) for l in lines if TITLE_RE.match(l)), None)
    if not title_match:
        raise ValueError("未找到形如 '# xxx 用法总结' 的标题行")
    word = title_match.group(1)

    sections = split_sections(lines)
    grammar_note = block_text(sections["语法特性"])
    core_meaning = block_text(sections["核心本源含义"])
    categories = parse_categories(sections["按语义分类"])
    collocations, sample_note = parse_collocations_and_note(sections["固定搭配速查表"])

    result = {
        "word": word,
        "grammar": {"countability": guess_countability(grammar_note), "note": grammar_note},
        "core_meaning": core_meaning,
        "categories": categories,
        "collocations": collocations,
    }
    if sample_note:
        result["sample_note"] = sample_note
    return result


def collect_md_files(input_path: Path):
    if input_path.is_dir():
        return sorted(input_path.glob("*.md"))
    return [input_path]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path, help="md 目录或单个 md 文件")
    ap.add_argument("--out-dir", type=Path, help="解析结果 json 输出目录")
    ap.add_argument("--verify", action="store_true", help="解析后立即用 render_md 反渲染，和原文件逐字比对，不写文件")
    args = ap.parse_args()

    if not args.out_dir and not args.verify:
        sys.exit("至少指定 --out-dir 或 --verify 之一")

    md_files = collect_md_files(args.input)
    if not md_files:
        sys.exit(f"没有找到 md 文件：{args.input}")

    mismatches, errors = [], []
    for path in md_files:
        try:
            data = parse_md(path)
        except Exception as e:
            errors.append((path.name, str(e)))
            continue

        if args.verify:
            original = path.read_text(encoding="utf-8").rstrip("\n")
            rebuilt = render_md(data).rstrip("\n")
            if original != rebuilt:
                mismatches.append(path.name)
                print(f"[DIFF] {path.name}")
            else:
                print(f"[OK]   {path.name}")

        if args.out_dir:
            args.out_dir.mkdir(parents=True, exist_ok=True)
            out_path = args.out_dir / f"{data['word']}.json"
            out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"写入 {out_path}")

    if errors:
        print(f"\n{len(errors)} 个文件解析出错：")
        for name, msg in errors:
            print(f"  {name}: {msg}")
    if args.verify:
        print(f"\n{len(md_files) - len(errors)} 个文件已比对，{len(mismatches)} 个存在差异。")


if __name__ == "__main__":
    main()
