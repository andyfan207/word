# objective 用法总结（基于 Silicon Valley 字幕语料，0 条）

> 说明：脚本对 "objective" 做词形自动展开，标注匹配到 object、objective、objectives 三种"相关词形"，实际抓取到3条例句，但经逐条核实：这3条原文分别是 "if I touched one object in this room"（object 作名词"物体"）、"I would like to formally object"（object 作动词"反对"）、"Gavin Belson does have two hours to formally object"（同样是动词"反对"）——三条无一例外都是名词/动词 object（物体/反对），与目标词 objective（目标/客观的）只是拼写词干偶合，并非同一词的词形变化，属于脚本把 objective 词干中包含的 "object" 子串误判为相关词形的典型噪音，应予全部剔除。
>
> 另外用 grep 在硅G_中英对照_全季.txt 中核实：全季语料中真正含 "objective"/"objectives" 这一具体拼写的台词一条也没有；但存在5条其派生副词 "objectively"（客观地）的用例，如 "And my numbers were, objectively, the most favorable."、"even just a little bit, you are objectively insane."、"is objectively worth 250 million dollars."（出现2次）、"You are objectively making a huge mistake."。这些是 objective 的副词派生形式，但脚本的词形展开列表未包含 "objectively"，故未被自动抓取进 txt 文件。本次任务聚焦目标词 objective 本身（名词"目标"/形容词"客观的"），该词形在全季语料中确认为0条真实命中，故本总结如实按0条处理，不借用 object 或 objectively 的例句凑数。

## 语法特性
本语料无有效样本，无法总结。（背景知识：objective 作名词"目标/目的"时为可数名词，如 a clear objective / multiple objectives；作形容词"客观的"时不可数。此为词典背景知识，非本语料实证，不作为正文内容。）

## 核心本源含义
无法基于本语料给出——objective 在《硅谷》字幕语料中未出现真实用例（名词/形容词形式均为0条，仅副词形式 objectively 出现5次，但不属于本词条统计范围）。

## 按语义分类
无——语料中不存在真正的 objective 用例，因此无法归纳语义分类。

## 固定搭配速查表
无法总结（0条真实例句）。

> 本词在《硅谷》字幕语料中真实命中确认为0条。脚本自动展开抓取的3条"例句"经核实全部为词干偶合的不同词 object（物体/反对），与目标词 objective 无关；语料中另有5条 objectively（客观地）的副词用法未被脚本抓取，因不属于 objective 本身的名词/形容词形式，本总结未纳入。如实说明，不为凑篇幅编造或混用其他词形的例句。
