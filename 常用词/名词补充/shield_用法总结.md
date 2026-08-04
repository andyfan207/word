# shield 用法总结（基于 Silicon Valley 字幕语料，0 条真实命中）

## 说明：词形展开异常，实际命中为0
常用词/shield.txt 开头提示"已自动匹配 'shield' 的相关词形：shiel、shield、shielded、shielding、shields、shy、shyer、shyest"，列出了4条例句。但逐条核对后发现，这4条例句的英文原句全部是 shy（害羞/不足）及其比较级、最高级 shyer/shyest，没有一条真正包含 shield 这个词形——是自动词形展开算法的严重误匹配，把拼写、发音都与 shield 无关的 shy 系列词错误地当成了 shield 的变形一并收纳进来。

原始命中的4条例句实际内容（均为 shy，非 shield）：
1. Well, he's still shy of his goal. / 他还没完成筹款目标
2. has a little crush on you. He's shy. / 对你有好感 不过他很害羞
3. I don't know why he's so shy. / 我也不知道他为啥这么害羞
4. Don't be shy. / 别不好意思

为核实是否真的完全没有 shield 一词，已用严格词边界的正则对全季中英对照字幕原文（硅G_中英对照_全季.txt）做了大小写不敏感检索：

```
grep -inE "\bshields?\b|\bshielded\b|\bshielding\b" 硅G_中英对照_全季.txt
```

结果为空，即《硅谷》全六季字幕中不存在 shield / shields / shielded / shielding 这些词形的任何一次出现。

## 结论
shield 在本剧字幕语料中零命中，不存在可供归纳的用法。为避免与 shy 一词的用法混淆或产生误导性内容，本文件不编造分类，也不挪用 shy 的例句冒充 shield 的用法。shy 是形容词，不属于本批次名词整理范围，本目录及词库中也未见 shy_用法总结.md，故此处仅作说明性摘录，不做进一步分析。

## 固定搭配速查表
（无——语料中无 shield 的真实例句，无法归纳固定搭配。）

> 语料自动匹配到4条例句，但经核实全部是形容词 shy 的相关词形，与名词/动词 shield 无关。经 grep 全季字幕二次确认，shield 一词在《硅谷》全剧中从未出现。如实报告命中数为0，未做任何编造或强行归类。
