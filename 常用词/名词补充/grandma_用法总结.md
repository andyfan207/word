# grandma 用法总结（基于 Silicon Valley 字幕语料，0 条）

## 说明：词形展开噪音核实结果

grandma.txt 中提示"已自动匹配 grandma 的相关词形：grand、grander、grandest、grandma、grandmas"，共抓取到22条例句。但逐条核实后发现，这22条例句全部是词根近似的**另一个独立单词 grand**（口语中表示"一千美元"的数量单位，如 "600 grand"、"250 grand"；以及形容词"盛大的/极好的"，如 "grand unveiling"、"grand prize"、"That would be grand"），**没有一条**真正出现了 grandma 或 grandmas 这个词本身。

为进一步确认，已对全季字幕语料文件 硅G_中英对照_全季.txt 做全文不区分大小写检索（`grep -ic "grandma"`），结果为 **0**——即整部《硅谷》字幕语料中，grandma 这个词完全没有出现过。

这是词形自动展开脚本的匹配噪音：grand 与 grandma 共享词干 "grand-"，脚本按前缀/词根相似性将二者误判为同一词的词形变体，实际上 grand 和 grandma 是两个语义、词源均不相关的独立单词。

## 结论

grandma 在本剧字幕语料中**命中0条真实例句**，无法进行语法特性、核心含义、语义分类等分析，如实说明，不做编造或扩写。22条被误匹配的例句均属于 grand 一词，不应计入 grandma 的用法统计。
