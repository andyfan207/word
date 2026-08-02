# goods 用法总结（《硅谷》字幕语料）

## 语法特性
语料中该词命中0条例句，无法基于语料判断其可数性。根据一般英语词典释义，goods在'商品/货物'这一含义下只有复数形式，没有对应的单数'a good'表示同一含义（单数good另有'利益、好处'等不同含义，与goods不是同一词的单复数关系）。

## 核心本源含义
根据一般词典释义（非语料证据）：goods 指用于买卖交易的商品、货物，也可引申用于固定短语（如deliver the goods，意为兑现承诺/拿出实际成果）。

## 按语义分类

## 固定搭配速查表
| 短语 | 中文含义 |
|---|---|

> 先用 python3 extract_sentences_v3.py goods 检索，因脚本对该词的词形展开逻辑把best/better/good都当作goods的相关词形，导致误判命中727条（明显是脚本bug而非goods的真实命中）。改用 python3 extract_sentences_v3.py goods --exact 精确匹配后命中0条；又用 grep -in '\bgoods\b' 直接核实原始语料文件，同样0命中，确认《硅谷》全季字幕语料中确实不包含goods一词。因此本文件未提供分类和例句，core_meaning与grammar.note仅为一般词典释义，不代表语料实际用法。
