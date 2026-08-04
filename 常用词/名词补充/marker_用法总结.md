# marker 用法总结（基于 Silicon Valley 字幕语料，0 条）

> 说明：marker.txt 自动展开列出了 mark、marker、markers 三种"相关词形"，共抓取到11条例句，但经逐条通读并用 `grep -in "\bmarker\b"` 与 `grep -in "\bmarkers\b"` 对全季字幕语料（硅G_中英对照_全季.txt）做全文检索核实，**全季语料中一次也没有出现过 marker/markers 这个词本身**（两次检索结果均为0条）。原始11条例句实际全部是词根 mark 的其他不同用法或撞名情况：
> - 人名 Mark（角色名，Mark Zuckerberg、Mark Pincus 等）：约6条；
> - 固定短语 question mark（问号）：约3条；
> - 动词 mark（标记）："Can I mark this deliverable as complete?"：1条。
> 三者虽与 marker 共享词根 mark，但 mark（标记/记号，动词或不可数抽象名词用法）与 marker（马克笔/记号笔/标志物，独立的施事者派生可数名词）是英语中两个不同的词，本身分属不同义项，本次提取脚本把它们全部误判为 marker 的词形变化，属于典型的"目标词是更高频词/相邻词根子串"的噪音模式，均予以排除。

## 结论
本组语料（《硅谷》全六季字幕）中未发现 marker 一词的任何真实用例，样本量为0，不做语义分类和固定搭配整理，如实说明该词在此语料中缺失，不编造例句。
