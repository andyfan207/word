# greet 用法总结

## 数据说明（重要）

检查了 greet.txt 中全部 8 条例句后发现：**没有一条是动词 greet（问候、迎接）的真实用法**。

这份语料标注为匹配 "g、greet、greeted、greeting、greets" 的词形，但实际匹配到的都是**字母 "G" 本身**，属于误匹配/噪音数据，具体包括：

| 序号 | 例句 | 实际含义 |
|---|---|---|
| 1 | Twitter, lowercase "t." Google, lowercase "g." | 小写字母 g（Google的首字母） |
| 2 | I keep the ten G's | "G" 作俚语指"千美元"（ten G's = 一万刀） |
| 3 | Oh, look, "D&G." | 品牌缩写 D&G 中的字母 |
| 4 | R-I-g-b-y. | 拼读单词 Rigby 时念到的字母 g |
| 5 | G-man, you busy...? | "G-man" 人名/称呼中的字母 G |
| 6 | A, four, six, capital G | 报读字符串时的"大写G" |
| 7 | capital G, two, nine, lowercase J | 同上，字符串报读场景 |
| 8 | Uh, G‐Gavin. | 结巴/重复时带出的字母 G（人名 Gavin 开头） |

## 结论
由于语料中不含 greet 一词的真实句子，无法按框架总结其"核心含义→分类搭配→固定短语"。这很可能是语料自动抓取脚本按字符串"g"做了宽泛匹配，把所有含孤立字母 g 的句子都收了进来，而真正的 greet/greeted/greeting/greets 例句在这批数据里缺失。

**建议**：如果需要总结 greet 的用法，需要重新提供实际包含该动词的例句（如 greet someone, greeted by, warm greeting 等），我可以另行分析。
