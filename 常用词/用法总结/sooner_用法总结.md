# sooner 用法总结（基于 Silicon Valley 字幕语料，2 条）

## 1. 核心本源含义

**sooner** 是 soon 的比较级（soon 源自古英语 *sōna*，"立即、马上"），字面意思是"更快地/更早地"，常见搭配包括 sooner or later（迟早）、would sooner do A than do B（宁愿做A也不做B）、no sooner...than...（一……就……）等。

## 2. 语料核实说明（重要）

`常用词/sooner.txt` 标注"已自动匹配 sooner 的相关词形：soon、sooner、soonest"，正文显示"共找到 46 条例句"。经逐条核对，这46条中**44条实际是 soon（原级"快、马上"）**，而不是目标词 sooner 本身；soonest（最高级）在全语料中一次都未出现。为避免把 soon 的用法误算作 sooner 的用法，已用 `grep -in "\bsooner\b"` 对完整语料文件 `硅G_中英对照_全季.txt` 做全文核实，确认 **sooner 作为独立词形，全季字幕中真实只出现 2 次**（另用 `grep -in "no sooner\|soonest"` 核实，两种搭配语料中均为 0 命中）：

- [S02E10] Sooner or later,
  迟早
- [S04E01] And Jared, he'd sooner commit hara-kiri than...
  贾里德 他宁愿立马切腹自杀也不要...

以下分类仅基于这 2 条真实的 sooner 例句展开，不掺入 soon 的用法（如需了解 soon 的完整用法，应参考 soon 本身的语料，而非本文件）。

## 3. 按典型搭配分类

### ① Sooner or later（固定搭配，"迟早"）
**典型结构：Sooner or later, + 陈述句**
这是英语中 sooner 最经典、最固化的搭配，几乎已成习语，表示"不管现在还是以后，某件事终将发生"。

- [S02E10] Sooner or later,
  迟早

### ② would sooner A than B（比较偏好句式，"宁愿……也不……"）
**典型结构：主语 + would sooner + 动词原形 + than + 动词原形**
表达在两个选项之间的强烈偏好取舍，语气比 would rather 更书面/夸张，常用于强调式的拒绝或调侃。

- [S04E01] And Jared, he'd sooner commit hara-kiri than...
  贾里德 他宁愿立马切腹自杀也不要...

## 4. 固定搭配速查

| 短语 | 中文含义 |
|---|---|
| sooner or later | 迟早、早晚 |
| would sooner A than B | 宁愿A也不B（强烈偏好） |
| no sooner...than...（语料未出现，但为常见搭配） | 一……就……（书面倒装句型） |

## 小结

sooner 在《硅谷》语料中真实样本极小（仅2条，需与词形自动展开时误并入的44条 soon 例句严格区分），但恰好覆盖了这个词最经典的两个固定搭配——sooner or later 和 would sooner A than B，可作为这两个搭配的可靠例证，但不足以反映 sooner 更广泛的用法（如比较级本身修饰时间的基础用法：Can you come sooner?）。
