#!/usr/bin/env python3
"""
把"分组辨析"目录下的 md 文件批量转成一个 xlsx：每个 md 一个 sheet，每个单词/短语一行。

用法：
    python3 md_vocab_to_xlsx.py <md目录> <输出.xlsx> [--include-overview]

设计说明（供以后处理 动词/形容词/名词 复用）：
- 只做格式解析和搬运，不改写、不重新生成任何词条内容。
- md 内部固定用六个维度描述每个词：本源 / 抽象化后的侧重点 / 使用场景搭配 /
  情感语气色彩 / 语法结构 / 例句；同一维度在不同文件里偶尔用了不同的字段名
  （比如"核心含义/本源""侧重点""典型结构"），统一收进 LABEL_ALIASES 做归一化。
- 标题层级用 ## / ### 表示"大分组 > 小分组"，按标题栈记录 分组路径，
  兼容只有 ## 一层（副词）和 ## + ### 两层（形容词）的文件。
- 有的分组只有一个词，不会再用 **词** 单独包一层，字段直接写在标题下面；
  也有的分组内部会先用一行 **word1 / word2**（近义辨析） 这样的装饰性小标题
  把几个词串成一组、再各自展开——这种"标题后面没有直接跟字段"的粗体行不会
  被当成词条，只有粗体行后面紧跟着字段的才会被当作一个词条。
- 00_*总览*.md 这类概览文件不是"每词一行"的结构，默认跳过，可用
  --include-overview 强制把它也整体转成一个 sheet（原样按段落存放）。
"""
import argparse
import re
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter

# 字段名 -> 规范列名（同一维度在不同文件里可能叫不同名字，按长度降序匹配，避免子串误命中）
LABEL_ALIASES = {
    "核心含义/本源": "本源",
    "本源/核心含义": "本源",
    "本源/核心含含义": "本源",  # 原文笔误（含含），原样兼容
    "核心本源含义": "本源",
    "核心含义": "本源",
    "本源": "本源",
    "需要特别说明": "本源",
    "抽象化后的侧重点": "抽象化后的侧重点",
    "侧重点": "抽象化后的侧重点",
    "引申逻辑": "抽象化后的侧重点",
    "典型结构与搭配": "使用场景/搭配",
    "典型结构与例句": "使用场景/搭配",
    "使用场景/搭配": "使用场景/搭配",
    "典型结构": "使用场景/搭配",
    "按义项/搭配分类": "使用场景/搭配",
    "固定搭配速查": "使用场景/搭配",
    "情感/语气色彩": "情感/语气色彩",
    "语法结构": "语法结构",
    "例句": "例句",
    "例句（原样取自语料）": "例句",
    "英汉对照例句": "例句",
}
LABELS_BY_LEN = sorted(LABEL_ALIASES, key=len, reverse=True)
# 这些字段内部常是"编号列表"形式，条目之间会有空行分隔——遇到空行不能像普通
# 字段那样直接收尾，要一直收到下一个真正的字段/词条/标题为止。
STICKY_LABELS = {"按义项/搭配分类", "固定搭配速查", "典型结构与例句"}

SUMMARY_LABELS = {
    "辨析小结", "程度对照小结", "轻度辨析小结", "正面质量类与负面质量类的反义对照",
    "本节小结", "本场说明", "结语", "说明",
}
# 各文件里给"整场/整组总结"起的名字五花八门（辨析小结(a/b)、本节小结、本场说明、结语……），
# 用关键词兜底识别 —— 但只用于"**label**：内容"这种一行写完的形式（真正的词条粗体
# 标题不会出现"冒号+说明性内容"这种写法，所以关键词匹配不会误伤词条名）。
SUMMARY_KEYWORDS = ("辨析小结", "小结", "说明", "结语", "对照", "辨析（")

FIELD_COLUMNS = [
    "本源",
    "抽象化后的侧重点",
    "使用场景/搭配",
    "情感/语气色彩",
    "语法结构",
    "例句",
]

HEADING_RE = re.compile(r"^(#{2,4})\s*(.*?)\s*$")  # 允许 '##' 光标题（无编号无文字）
BOLD_LABEL_RE = re.compile(r"^\*\*([^*]+)\*\*[：:]\s*(.*)$")
WORD_HEADER_RE = re.compile(r"^\*\*([^*]+)\*\*\s*(?:[（(][^）)]*[）)])?\s*$")
NUM_TOKEN_RE = re.compile(r"^([（(]?[一二三四五六七八九十百0-9]+[）)]?)[、.．]?\s*(.*)$")
CJK_RE = re.compile(r"[一-鿿]")
EXAMPLE_LINE_RE = re.compile(r"^\*[^*].*$")  # 无字段标签的"三段式"文件里，单星号包裹的例句行


def match_label(line: str):
    """识别一行是否是"字段名：内容"，兼容 **字段名**：内容 和普通 字段名：内容 两种写法。"""
    bm = BOLD_LABEL_RE.match(line)
    if bm and bm.group(1) in LABEL_ALIASES:
        return LABEL_ALIASES[bm.group(1)], bm.group(1), bm.group(2).strip()
    for label in LABELS_BY_LEN:
        for sep in ("：", ":"):
            prefix = label + sep
            if line.startswith(prefix):
                return LABEL_ALIASES[label], label, line[len(prefix):].strip()
    return None, None, None


def match_summary(line: str):
    """行内总结："**辨析小结**：内容" 这种一行写完的形式。真正的词条粗体标题不会用
    "冒号+说明性内容"这种写法，所以这里可以放心用关键词做宽松匹配。"""
    bm = BOLD_LABEL_RE.match(line)
    if bm and (bm.group(1) in SUMMARY_LABELS or any(kw in bm.group(1) for kw in SUMMARY_KEYWORDS)):
        return bm.group(2).strip()
    return None


def match_summary_header(line: str):
    """多行总结的起始行，如 "**辨析小结（一句话记忆口诀）**"，后面不跟冒号，内容在接下来几行。
    这里必须严格匹配（去掉装饰性括注后完全等于总结类标签），否则会误伤像
    "**over sb's eyes（习语片段说明）**" 这种括注恰好带"说明"二字的真实词条标题。"""
    wm = WORD_HEADER_RE.match(line)
    return bool(wm and strip_annotation(wm.group(1)) in SUMMARY_LABELS)


def split_heading(text: str):
    """'一、习惯/常态：...' -> ('一', '习惯/常态：...')；无编号则原样返回标题部分。"""
    m = NUM_TOKEN_RE.match(text)
    if m:
        return m.group(1), m.group(2).strip()
    return "", text.strip()


def strip_annotation(text: str) -> str:
    """去掉词条名末尾的中文装饰性括注（如"（近义辨析）"），保留英文短语内部本就有的括号。"""
    m = re.match(r"^(.*?)\s*[（(]([^）)]*)[）)]\s*$", text)
    if m and CJK_RE.search(m.group(2)):
        return m.group(1).strip()
    return text.strip()


def derive_single_word(group_title: str) -> str:
    """分组只有一个词/模板短语、没有单独的 **词** 粗体行时，从分组标题反推词名。
    标题可能是 '类别名：word' 或 'word（类别名）' 两种写法，都要把类别名剥掉。"""
    t = strip_annotation(group_title)
    if "：" in t:
        t = t.split("：", 1)[1].strip()
    elif t.count(":") == 1:
        t = t.split(":", 1)[1].strip()
    return strip_annotation(t)


def next_nonblank(lines, i):
    for j in range(i + 1, len(lines)):
        s = lines[j].strip()
        if s:
            return s
    return None


class WordBlock:
    __slots__ = ("word", "fields")

    def __init__(self, word):
        self.word = word
        self.fields = {c: "" for c in FIELD_COLUMNS}

    def add(self, canon_label, content):
        if not content:
            return
        if self.fields[canon_label]:
            self.fields[canon_label] += "\n" + content
        else:
            self.fields[canon_label] = content


def flush_group(rows, path_stack, note_lines, words, summary):
    if not words:
        return
    group_num, group_title = path_stack[-1]
    group_path = " > ".join(f"{n}、{t}" if n else t for n, t in path_stack)
    note = "\n".join(note_lines).strip()
    for wb in words:
        row = {
            "分组编号": group_num,
            "分组标题": group_title,
            "分组路径": group_path,
            "单词/短语": wb.word,
            **wb.fields,
            "分组说明": note,
            "辨析小结": summary.strip(),
        }
        rows.append(row)


def parse_md_file(path: Path):
    """解析一个"分组辨析"md 文件，返回 dict 行的列表（每个单词/短语一行）。"""
    lines = path.read_text(encoding="utf-8").splitlines()

    rows = []
    path_stack = []  # [(num, title), ...] 当前标题栈（## / ### ...）

    note_lines, words, summary_parts = [], [], []
    cur_word = None
    pending_field = None  # 当前正在累积内容的规范字段名
    sticky = False  # True 时空行不打断 pending_field 的累积
    list_field = None  # "编号列表"类字段（如 rather 的按义项分类），整个词条范围内兜底
    collecting_summary = False  # 正在收集一段跨多行的"总结/说明"文字
    prose_mode = False  # 该词没有任何标准字段标签，整段散文式描述，靠启发式兜底分流

    def close_group():
        nonlocal note_lines, words, summary_parts, cur_word, pending_field, sticky, list_field, collecting_summary, prose_mode
        flush_group(rows, path_stack, note_lines, words, "\n\n".join(summary_parts))
        note_lines, words, summary_parts = [], [], []
        cur_word, pending_field, sticky, list_field = None, None, False, None
        collecting_summary, prose_mode = False, False

    i = 0
    while i < len(lines):
        raw_line = lines[i]
        line = raw_line.strip()

        h = HEADING_RE.match(raw_line) if raw_line.lstrip().startswith("#") else None
        if h and 2 <= len(h.group(1)) <= 4:
            level = len(h.group(1))
            depth = level - 2  # ## -> 0, ### -> 1 ...
            if path_stack:
                close_group()
            path_stack = path_stack[:depth]
            num, title = split_heading(h.group(2))
            path_stack.append((num, title))
            i += 1
            continue

        if not path_stack:
            i += 1
            continue  # 文件级引言段落（# 标题下方），不属于任何分组

        if not line:
            if not sticky:
                pending_field = None
            i += 1
            continue

        summ = match_summary(line)
        if summ is not None:
            summary_parts.append(summ)
            pending_field, sticky, list_field = None, False, None
            collecting_summary, prose_mode = True, False
            i += 1
            continue

        if match_summary_header(line):
            # 多行总结的起始行，例如 "**辨析小结（一句话记忆口诀）**"，内容在后续几行
            pending_field, sticky, list_field = None, False, None
            collecting_summary, prose_mode = True, False
            i += 1
            continue

        wm = WORD_HEADER_RE.match(line)
        if wm:
            nxt = next_nonblank(lines, i)
            nxt_is_field = bool(nxt) and (match_label(nxt)[0] is not None or match_summary(nxt) is not None)
            nxt_is_header = bool(nxt) and (WORD_HEADER_RE.match(nxt) is not None)
            if nxt_is_field:
                cur_word = WordBlock(strip_annotation(wm.group(1)))
                words.append(cur_word)
                pending_field, sticky, list_field, prose_mode = None, False, None, False
            elif nxt is not None and not nxt_is_header:
                # 没有任何标准字段标签，是纯散文式描述的词条（如动词"创造生产类"里的写法）
                cur_word = WordBlock(strip_annotation(wm.group(1)))
                words.append(cur_word)
                pending_field, sticky, list_field, prose_mode = None, False, None, True
            # 否则这只是一行装饰性的小标题（如 **a / b**（近义辨析）），
            # 真正的词条在紧随其后的 **a** / **b** 粗体行里，这里跳过不处理。
            collecting_summary = False
            i += 1
            continue

        if line.startswith("说明：") or line.startswith("说明:"):
            note_lines.append(re.split("[：:]", line, maxsplit=1)[-1].strip())
            pending_field, sticky, collecting_summary = None, False, False
            i += 1
            continue

        canon, raw_label, content = match_label(line)
        if canon:
            if cur_word is None:
                # 分组只有一个词，字段直接写在标题下面
                cur_word = WordBlock(derive_single_word(path_stack[-1][1]))
                words.append(cur_word)
            cur_word.add(canon, content)
            pending_field = canon
            sticky = raw_label in STICKY_LABELS
            if sticky:
                list_field = canon
            collecting_summary, prose_mode = False, False
            i += 1
            continue

        # 既不是标题/粗体词/说明/字段行 —— 要么是字段续行，要么是总结续行，要么是散文词条内容
        if collecting_summary:
            if summary_parts:
                summary_parts[-1] += "\n" + line
            else:
                summary_parts.append(line)
        elif cur_word is not None and prose_mode:
            canon_target = "例句" if EXAMPLE_LINE_RE.match(line) else "本源"
            cur_word.add(canon_target, line)
        elif cur_word is not None and pending_field:
            cur_word.add(pending_field, line)
        elif cur_word is not None and list_field:
            # 编号列表字段内部嵌套了其他行（如 rather 各义项自己的子说明），兜底收进列表字段
            cur_word.add(list_field, line)
        elif cur_word is None:
            note_lines.append(line)
        # else: 已有词条但没有正在累积的字段（如词条末尾的孤立说明行），忽略避免污染数据
        i += 1

    if path_stack:
        close_group()

    return rows


def parse_overview_file(path: Path):
    """概览类 md（如 00_语义场森林总览.md）不是逐词结构，按段落原样存一个 sheet。"""
    rows = []
    section = ""
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        h = HEADING_RE.match(raw_line) or re.match(r"^(#)\s+(.*\S)\s*$", raw_line)
        if h:
            section = h.group(2).strip()
            continue
        rows.append({"分组": section, "内容": line.lstrip("- ").strip()})
    return rows


ALL_COLUMNS = [
    "分组编号",
    "分组标题",
    "分组路径",
    "单词/短语",
    *FIELD_COLUMNS,
    "分组说明",
    "辨析小结",
]


def sheet_name_for(path: Path) -> str:
    name = path.stem
    name = re.sub(r"^\d+_", "", name)  # 去掉排序前缀数字，Excel 里更好读
    return name[:31] or path.stem[:31]


def autosize(ws):
    widths = {"本源": 45, "抽象化后的侧重点": 40, "使用场景/搭配": 32, "例句": 55,
              "分组说明": 35, "辨析小结": 45, "分组路径": 25, "分组标题": 25,
              "单词/短语": 18, "情感/语气色彩": 22, "语法结构": 26, "分组编号": 8}
    for idx, col in enumerate(ws[1], start=1):
        ws.column_dimensions[get_column_letter(idx)].width = widths.get(col.value, 18)


def build_workbook(md_dir: Path, out_path: Path, include_overview: bool):
    md_files = sorted(p for p in md_dir.glob("*.md"))
    if not md_files:
        sys.exit(f"目录下没有 md 文件：{md_dir}")

    wb = Workbook()
    wb.remove(wb.active)
    total = 0

    for path in md_files:
        is_overview = "总览" in path.stem
        if is_overview and not include_overview:
            print(f"跳过概览文件：{path.name}（如需转换加 --include-overview）")
            continue

        ws = wb.create_sheet(title=sheet_name_for(path))

        if is_overview:
            rows = parse_overview_file(path)
            columns = ["分组", "内容"]
        else:
            rows = parse_md_file(path)
            columns = ALL_COLUMNS

        ws.append(columns)
        for cell in ws[1]:
            cell.font = Font(bold=True)
        for row in rows:
            ws.append([row.get(c, "") for c in columns])
        for r in ws.iter_rows(min_row=2):
            for cell in r:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "A2"
        autosize(ws)

        total += len(rows)
        print(f"{path.name:28s} -> sheet「{ws.title}」 {len(rows)} 行")

    wb.save(out_path)
    print(f"\n共 {total} 行，已写入 {out_path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("md_dir", type=Path, help="分组辨析 md 文件所在目录")
    ap.add_argument("out_xlsx", type=Path, help="输出 xlsx 路径")
    ap.add_argument("--include-overview", action="store_true", help="把 00_*总览*.md 也转成一个 sheet")
    args = ap.parse_args()

    build_workbook(args.md_dir, args.out_xlsx, args.include_overview)


if __name__ == "__main__":
    main()
