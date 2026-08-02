# clothes 用法总结（《硅谷》字幕语料）

## 语法特性
语料中两条真实命中均以复数 clothes 出现（fancy clothes / my clothes on），无冠词、无单数标记，符合 clothes 作为恒复数集合名词的常规用法——泛指身上穿的衣物整体，不说 "a clothe"，也不与数词直接连用（不说 "two clothes"，需用 pieces/items of clothes 或改用 clothing）。

## 核心本源含义
clothes 本源指人身上穿着的衣物（总称、集合概念），强调"穿在身上的一整套衣着"，恒为复数形式。

## 按语义分类

### 1. 泛指身上穿着的衣物（总称）——(形容词) + clothes；with one's clothes on
两条命中分别是名词短语作宾语（fancy clothes，衣物的整体）和固定表达 with sb's clothes on（穿着衣服，强调"没脱衣服"）。
- it gave me a house, money, fancy clothes, / 它给了我房子 金钱 华服
- when I walked into the swimming pool with my clothes on, / 走进泳池的时候 你们都觉得我疯了

## 固定搭配速查表
| 短语 | 中文含义 |
|---|---|
| fancy clothes | 华丽的衣服 |
| with one's clothes on | 穿着衣服（没脱衣服） |

> extract_sentences_v3.py 对 clothes 做词形展开时把 cloth（布料，不同词）、clothe（动词，穿衣）、clothed（该动词的过去分词/形容词，如 fully clothed）、clothing（不可数近义词，如 a change of clothing）都当作 clothes 的变体一并给出，共5条；但用 --exact 精确核实后，真正属于名词 clothes 本身的命中只有2条（其余3条分别是 clothing ×2、clothed ×1，属于相关但不同的词/形式，未计入本总结）。样本量很小（仅2条），仅够支撑"恒复数集合名词、泛指衣物"这一最基本用法，未观察到其他引申义。
