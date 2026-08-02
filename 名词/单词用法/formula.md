# formula 用法总结（《硅谷》字幕语料）

## 语法特性
脚本自动展开词形时误将"form"识别为formula的相关变体（词形展开bug，二者是完全不同的词，非拼写误差），据此返回的13条例句实为form，非formula。改用--exact精确匹配及grep对原文全文核实，formula/formulas/formulae均命中0条，语料中不含该词，无法判断可数性。

## 核心本源含义
根据一般词典释义（非语料证据）：formula本义指数学、化学等领域中固定的公式，引申可指解决问题的固定套路、方法（如success formula），也可指配方（如婴儿配方奶粉baby formula）。

## 按语义分类

## 固定搭配速查表
| 短语 | 中文含义 |
|---|---|

> 已用 python3 extract_sentences_v3.py formula 提取，脚本词形自动展开时误报"form"为formula的相关变体（词形展开bug），据此返回的13条例句经核实全部实为"form"（表格/文件/形式之意），并非formula本身，已予以排除，不计入本文件。改用 python3 extract_sentences_v3.py formula --exact 及 grep -inE "\bformula[e|s]?\b" 对原始字幕全文核实，均命中0条。因此《硅谷》全季字幕语料中不含formula这个词，无法产出该词的分类、例句与固定搭配，categories/collocations留空，未编造例句凑数。
