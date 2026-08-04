# agent 用法总结（基于 Silicon Valley 字幕语料，11 条，噪音剔除后实际2条）

> 说明：语料按词形自动展开还匹配到 age（共9条：Jaden, age five / stone age / under the age of 18 / in terms of...age / by the age of 120 / Age has not dulled... / as many millions as your age / coming-of-age story）。age 是与 agent 完全无关的独立单词（"年龄/时代"），并非 agent 的词形变化，之所以被自动匹配到，是脚本把 agent 词干中包含的 "age" 子串误判为相关词形，属于典型的"目标词是噪音词的子串"噪音。经逐条核实（并用 grep 在硅G_中英对照_全季.txt 中确认全剧仅有2条真正含 agent/agents 的台词），本总结剔除全部9条 age 噪音，仅对真正的 agent 用例（2条）做说明。

## 语法特性
agent 是规则可数名词（an agent, agents），但语料中真正的2条用例均为单数、且都不带冠词直接跟在介词/系动词之后（as a rogue agent, an...agent），样本过小，不足以归纳复数或其他句法特征。

## 核心本源含义
agent 源自拉丁语 agere（行动、做事），本源指"代表某一方行事、施加作用的行为者"。这一核心概念可以指人（代表某方立场、往往不受约束地自行其是的人，如 rogue agent），也可以指代替人类执行任务的程序/系统（人工智能领域的 intelligent agent，即"智能体"）。语料中恰好各留下1条对应这两个方向的用例。

## 按语义分类

### 1. 独自行事、不受约束的人——(acting as) a rogue agent
样本仅1条，指某人脱离组织安排、以个人名义行动。
- then he's acting as a rogue agent. / 那么他就是以个人名义做的

### 2. 计算机/人工智能术语：智能体/代理程序——(intelligent, semi-autonomous) agent
样本仅1条，指代替人类自动执行任务的软件系统，是《硅谷》后期剧情中人工智能话题下的用法。
- through an intelligent, semi‐autonomous agent, / 通过创建一个半自动的智能代理

## 固定搭配速查表
| 短语 | 中文含义 |
|---|---|
| rogue agent | 独断专行、不受约束的人（字面：叛离的特工/代理人） |
| (intelligent/autonomous) agent | （智能/自主）代理程序，智能体 |

> 语料自动匹配到11条，其中9条实为无关词 age 的误匹配噪音，已全部剔除；真正的 agent 用例仅2条，属于极小样本，两条恰好分别对应"人"与"软件系统"两个不同义项，未做过度归纳或编造扩写，如实呈现。
