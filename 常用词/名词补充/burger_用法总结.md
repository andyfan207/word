# burger 用法总结（基于 Silicon Valley 字幕语料，5 条）

## 语法特性
burger 表示具体的"汉堡（包）"食物时是规则可数名词（a burger, burgers）。语料中5条例句里有4条是 burger 作为品牌专名 "Burger King" 的组成部分出现，此时整体作专有名词，不加冠词、不变复数；仅1条是该词作普通可数名词的字面食物用法。

## 核心本源含义
burger 是 hamburger 的截短俚语形式，本源指"夹肉饼的面包"这种快餐食物。语料中的用法几乎被剧中反复出现的连锁快餐品牌"Burger King"（汉堡王，第一季多集情节中反复被提及/调侃）占据，仅有1条是该词脱离品牌名的字面食物用法。

## 按语义分类

### 1. 专有品牌名：Burger King（汉堡王）
剧中第一季反复出现的快餐品牌梗（角色被建议"去汉堡王工作"、讨论汉堡王的选址策略与营销话题等）。
- Go work at Burger King. / 你可以去汉堡王工作
- Have any of you ever eaten at "Burger King"? / 你们中有人吃过'汉堡王'吗
- go to the nearest Burger King location / 去最近的'汉堡王'
- And I'm sure that Burger King and sesame seeds / 我相信'汉堡王'和芝麻

### 2. 字面食物义：汉堡（包）
- And their selection consists solely of these burgers, / 他们只卖汉堡

## 固定搭配速查表
| 短语 | 中文含义 |
|---|---|
| Burger King | 汉堡王（连锁快餐品牌） |
| eat at Burger King | 在汉堡王吃饭 |
| these burgers | （字面）这些汉堡 |

> 特别说明：脚本自动提取的 burger.txt 原始4条例句全部是品牌专名"Burger King"，未见字面食物义。为核实是否存在类似此前"king"组处理时遇到的品牌名污染问题，已用 grep 复核 硅G_中英对照_全季.txt 全文，确认全季共有5处词边界匹配的 burger/burgers，其中4处确为"Burger King"品牌名——这些属于目标词 burger 的真实出现（只是恰好都嵌在品牌名里），提取无误；另有1处（"these burgers"/"他们只卖汉堡"，位于第一季关于汉堡王菜单的讨论中）是被提取脚本遗漏的真实字面食物用法，已在本总结中补充收录。样本量小（5条）且被单一品牌梗高度主导，如实说明，不做过度扩展。
