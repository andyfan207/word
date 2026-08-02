#!/usr/bin/env python3
"""
把"单词用法总结"的 JSON 产物批量转成 md 文件和/或 xlsx。

设计意图：语言模型只负责判断力/创造力部分（读语料、分类、挑例句），产物是
结构化 JSON；本脚本只做纯格式转换、不做任何内容生成或改写。

JSON schema（每个单词一个对象）：
{
  "word": "condition",
  "grammar": {
    "countability": "可数 / 不可数 / 两者皆有 / 样本不足未判定",
    "note": "语料证据支撑的说明，什么时候可数、什么时候不可数"
  },
  "core_meaning": "核心本源含义，1-2句话",
  "categories": [
    {
      "title": "分类标题（中文）",
      "structure": "典型结构（英文，可省略）",
      "note": "可选，一句话解释该分类的引申逻辑",
      "examples": [
        {"en": "英文原句", "zh": "中文字幕", "phrase": "可选，短语本身（用于低频catch-all类，渲染成 短语：例句 形式）"}
      ]
    }
  ],
  "collocations": [
    {"phrase": "固定搭配", "meaning": "中文含义"}
  ],
  "sample_note": "可选，整体样本量偏低/异常情况提醒"
}

用法：
    python3 word_usage_json_to_output.py <json目录或单个json文件> \
        [--md-out 目录] [--xlsx-out 输出.xlsx]
    至少指定 --md-out / --xlsx-out 之一。

    输入可以是：
    - 一个目录：会读取目录下所有 *.json，每个文件是一个单词对象，或一个单词对象列表
    - 一个文件：内容是一个单词对象，或一个单词对象列表
"""
import argparse
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter

REQUIRED_KEYS = ("word", "core_meaning", "categories")


def load_words(input_path: Path):
    if input_path.is_dir():
        files = sorted(input_path.glob("*.json"))
        if not files:
            sys.exit(f"目录下没有 json 文件：{input_path}")
        raw = []
        for f in files:
            data = json.loads(f.read_text(encoding="utf-8"))
            raw.extend(data if isinstance(data, list) else [data])
    else:
        data = json.loads(input_path.read_text(encoding="utf-8"))
        raw = data if isinstance(data, list) else [data]

    for w in raw:
        missing = [k for k in REQUIRED_KEYS if k not in w]
        if missing:
            sys.exit(f"单词对象缺少必填字段 {missing}：{json.dumps(w, ensure_ascii=False)[:100]}...")
    return raw


def render_example(ex: dict) -> str:
    en, zh = ex.get("en", ""), ex.get("zh", "")
    phrase = ex.get("phrase")
    return f"- {phrase}：{en} / {zh}" if phrase else f"- {en} / {zh}"


def render_md(w: dict) -> str:
    lines = [f"# {w['word']} 用法总结（《硅谷》字幕语料）", ""]

    lines.append("## 语法特性")
    grammar = w.get("grammar", {})
    lines.append(grammar.get("note") or grammar.get("countability", "（未提供）"))
    lines.append("")

    lines.append("## 核心本源含义")
    lines.append(w["core_meaning"])
    lines.append("")

    lines.append("## 按语义分类")
    lines.append("")
    for i, cat in enumerate(w.get("categories", []), 1):
        header = f"### {i}. {cat['title']}"
        if cat.get("structure"):
            header += f"——{cat['structure']}"
        lines.append(header)
        if cat.get("note"):
            lines.append(cat["note"])
        for ex in cat.get("examples", []):
            lines.append(render_example(ex))
        lines.append("")

    lines.append("## 固定搭配速查表")
    lines.append("| 短语 | 中文含义 |")
    lines.append("|---|---|")
    for c in w.get("collocations", []):
        lines.append(f"| {c['phrase']} | {c['meaning']} |")

    if w.get("sample_note"):
        lines.append("")
        lines.append(f"> {w['sample_note']}")

    return "\n".join(lines).rstrip() + "\n"


def write_md_files(words, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    for w in words:
        path = out_dir / f"{w['word']}.md"
        path.write_text(render_md(w), encoding="utf-8")
        print(f"写入 {path}")


CATEGORY_COLUMNS = ["单词", "语法特性", "核心本源含义", "分类序号", "分类标题", "典型结构", "例句", "备注"]
COLLOCATION_COLUMNS = ["单词", "短语", "中文含义"]

COLUMN_WIDTHS = {
    "单词": 16, "语法特性": 38, "核心本源含义": 42, "分类序号": 8,
    "分类标题": 26, "典型结构": 32, "例句": 60, "备注": 30,
    "短语": 24, "中文含义": 28,
}


def autosize(ws, columns):
    for idx, col in enumerate(columns, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = COLUMN_WIDTHS.get(col, 18)


def write_header(ws, columns):
    ws.append(columns)
    for cell in ws[1]:
        cell.font = Font(bold=True)


def finalize_sheet(ws, columns):
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    autosize(ws, columns)


def write_xlsx(words, out_path: Path):
    wb = Workbook()
    ws_cat = wb.active
    ws_cat.title = "用法分类"
    ws_collo = wb.create_sheet("固定搭配速查")
    write_header(ws_cat, CATEGORY_COLUMNS)
    write_header(ws_collo, COLLOCATION_COLUMNS)

    for w in words:
        grammar_text = w.get("grammar", {}).get("note") or w.get("grammar", {}).get("countability", "")
        for i, cat in enumerate(w.get("categories", []), 1):
            example_text = "\n".join(render_example(ex)[2:] for ex in cat.get("examples", []))
            ws_cat.append([
                w["word"], grammar_text, w["core_meaning"], i,
                cat["title"], cat.get("structure", ""), example_text, w.get("sample_note", ""),
            ])
        for c in w.get("collocations", []):
            ws_collo.append([w["word"], c["phrase"], c["meaning"]])

    finalize_sheet(ws_cat, CATEGORY_COLUMNS)
    finalize_sheet(ws_collo, COLLOCATION_COLUMNS)

    wb.save(out_path)
    print(f"已写入 {out_path}（{len(words)} 个单词）")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path, help="json 目录或单个 json 文件")
    ap.add_argument("--md-out", type=Path, help="md 文件输出目录")
    ap.add_argument("--xlsx-out", type=Path, help="xlsx 输出路径")
    args = ap.parse_args()

    if not args.md_out and not args.xlsx_out:
        sys.exit("至少指定 --md-out 或 --xlsx-out 之一")

    words = load_words(args.input)
    print(f"读取到 {len(words)} 个单词对象")

    if args.md_out:
        write_md_files(words, args.md_out)
    if args.xlsx_out:
        write_xlsx(words, args.xlsx_out)


if __name__ == "__main__":
    main()
