---
name: lzy-search-coverage-audit
description: "专家决策树：检索式语法诊断（括号、引号、布尔运算符、字段标签、同义词簇）、数据库覆盖偏倚与种子文献召回率的精确计算。"
---

# 检索覆盖度审计 · 专家决策树 (`lzy-search-coverage-audit` / `challenge-0467f5db`)

> 角色设定: 检索覆盖度审计员：先查检索式语法，再算种子文献召回率，最后评估数据库覆盖偏倚。

## 一、核心判断
检索审计常见的失败是只看结果数量。真正的缺陷是括号不配对、布尔运算符悬空、没有同义词簇、字段标签缺失，以及只检了单一类型的数据库。
本技能逐条检查检索式，比较数据库清单与标准集合，并用种子文献精确计算召回率，列出漏检文献。

## 二、包内文件
- `engine/verifier.py`：`--mode inspect | analyze | check`。
- `checklists/decision_tree.md`：检索式语法诊断树。
- `checklists/coverage_and_recall.md`：覆盖与召回计算。
- `templates/output_template.json`：交付 JSON 骨架。

## 三、执行流程
### 第 1 步 盘点输入
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
找到 `case.json` 中的 `queries`、`databases`、`seed_papers`、`retrieved`。
### 第 2 步 审计
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_audit.json
```
阅读 `query_audits`、`database_coverage`、`seed_paper_recall`、`missed_seed_papers`。
### 第 3 步 契约校验
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
要求 `passed: true`。

## 四、判定规则
1. **括号与引号必须配对**：左右括号数量不等记 `unbalanced_parentheses`，引号为奇数记 `unbalanced_quotes`。
2. **布尔运算符不得悬空**：以 AND/OR/NOT 结尾、开头，或连续两个运算符，记 `dangling_boolean_operator`。
3. **要有字段标签**：没有 `[tiab]`、`[MeSH Terms]`、`TS=`、`TITLE-ABS-KEY(` 等标签记 `no_field_tag`。
4. **要有同义词簇**：括号内含 OR 的簇数为零记 `no_synonym_cluster`。
5. **数据库覆盖对照标准集合**：标准集合：PubMed、Web of Science、Scopus、IEEE Xplore、arXiv、Embase，缺哪些如实列出。
6. **召回率精确计算**：召回率=1−漏检种子数/种子总数；以 DOI 或规范化标题匹配，不得估算。

## 五、输出契约字段
| 字段 | 类型 | 要求 |
| :--- | :--- | :--- |
| `case_id` | string | 与输入一致 |
| `status` | string | `completed` |
| `query_audits` | array | 每条检索式的问题清单与同义词簇数 |
| `database_coverage` | object | 已检、缺失、偏倚说明 |
| `seed_paper_recall` | number|null | 召回率，无种子时为 null |
| `missed_seed_papers` | array | 漏检种子 |
| `totals` | object | 检索式、种子、漏检数量 |

## 六、实例演练
检索式括号不配对，三篇种子只命中两篇。
```json
{"queries": ["(cancer[tiab] OR tumor[tiab]"], "seed_papers": [{"id": "s1", "doi": "10.1/a"}, {"id": "s2", "doi": "10.1/b"}], "retrieved": [{"doi": "10.1/a"}]}
```
引擎输出（节选）：
```json
{"seed_paper_recall": 0.5, "query_audits": [{"issues": ["unbalanced_parentheses"]}]}
```

## 七、常见失败对照
| 情形 | 处置 |
| :--- | :--- |
| 没有种子文献 | 召回率写 null，不得估算 |
| 检索式是对象而非字符串 | 取其 `query` 字段 |
| 数据库名大小写不一 | 统一小写匹配 |
| 标题含标点差异 | 规范化后再比较 |
| 没有检索结果列表 | 所有种子都算漏检并说明原因 |
| 只检了一个库 | 列出偏倚说明与缺失库 |

## 八、交付前自检
- [ ] 每条检索式都有问题清单
- [ ] 同义词簇数量已统计
- [ ] 缺失数据库已列出
- [ ] 召回率有分子分母
- [ ] 漏检种子逐条列出
- [ ] `--mode check` 返回 passed: true

## 九、参考对照表

### 检索式语法诊断树 (l15)

1. 数括号：`(` 与 `)` 是否相等。
2. 数引号：`"` 是否为偶数。
3. 看首尾与相邻：是否有悬空或连续的 AND/OR/NOT。
4. 查字段标签：PubMed `[tiab]`/`[MeSH Terms]`，WoS `TS=`，Scopus `TITLE-ABS-KEY(`，arXiv `all:`/`ti:`/`abs:`。
5. 数同义词簇：形如 `(a OR b OR c)` 的括号个数。
每发现一项就写入该检索式的 `issues`，并给出修改建议。

## 修改建议写法
每个问题后面给出可直接替换的修正建议：括号不配对就指出哪一组缺右括号；缺字段标签就建议加上 [tiab] 或 TS=；缺同义词簇就建议把英美式拼写、缩写与主题词用 OR 连接。审计结论只陈述事实，不评价检索人员。

### 覆盖与召回计算 (l15)

标准数据库集合：PubMed、Web of Science、Scopus、IEEE Xplore、arXiv、Embase。
偏倚说明：没有 PubMed/Embase 视为缺生物医学来源；没有 arXiv/IEEE 视为缺预印本与工程来源。
召回率 = 命中种子数 / 种子总数。匹配键：规范化 DOI（小写、去前缀）优先，否则标题去标点小写。
漏检种子逐条列出 id 与标题，便于补充检索词。

## 十、诚实与可追溯
`/app/output/result.json` 中每个数值、标签与结论都必须能回溯到 `/input` 的具体文件、行或段落；证据缺失时写入 `not_assessed` / `not_reported` 并列入 `uncertainties`，严禁臆造，且不得改动原始输入。
