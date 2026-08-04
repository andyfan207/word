# princess 用法总结（基于 Silicon Valley 字幕语料，3 条，其中2条为不同词 prince 的自动匹配噪音）

## 语法特性
princess 是可数名词，指公主/女性王室成员，语料中唯一的真实用例是比喻性的定语用法（princess code），不涉及复数或其他语法变化，样本过小无法归纳更多语法特征。

## 核心本源含义
princess 本源指国王/王子之女，或王子的妻子，即女性王室成员（"公主/王妃"）。由这一身份延伸出比喻义：形容某人（尤其男性）表现得像被宠坏的公主一样嗲气、矫情、经不起吃苦，带戏谑或轻微嘲讽语气。语料中唯一例句正是这一比喻用法。

## 按语义分类

### 1. 比喻义：嗲气矫情如公主一般——princess + N（戏谑贬义定语）
用"公主"讽刺挖苦某人（尤其男性角色）软弱娇气、经不起磨练，语料中用于嘲讽 Big Head 写代码时的娇气表现。
- Why don't you go inside and write some princess code? / 不如你这个小公主进屋写几行代码

## 固定搭配速查表
| 短语 | 中文含义 |
|---|---|
| princess + N（戏谑定语） | 嗲气/娇气得像公主一样的…… |

## 核查说明
本词条脚本自动词形展开还列出了 prin、prince、princesses 三种形式，其中 prin、princesses 在全季语料中均未实际出现（空噪音）；prince（王子）匹配到2条，经 `grep -niE '\bprince\b'` 核实全季语料原文，这2条全部出自剧中虚构电视节目名《The Prince of Puget Sound》（普吉湾的王子）：
- Over here, The Prince of Puget Sound. / 这里是《普吉湾的王子》
- Prince of Puget Sound? / 《普吉湾的王子》？

prince 是与 princess 语义相关但并非同一词形变化的独立词（阳性对应词，而非 princess 的屈折形式），且这2条本身是虚构节目专名的一部分，与普通名词的语义用法无关，故予以排除，不计入本词条分析。

> 排除噪音后，princess 本身的真实例句仅1条，样本极小，如实呈现，未强行扩展分类或编造额外例句凑数。
