---
name: lzy-remove-defensive-hedge
description: "Expert decision tree for pruning redundant defensive hedging in clinical/biomedical manuscripts while strictly locking observational design bounds, negative findings, and numbers."
---

# 去除稿件中的冗余防御性表达 · 专家决策树 (`lzy-remove-defensive-hedge` / `challenge-44dab433`)

> 角色设定 / Role: 临床期刊审稿编辑。Your job is to strip away empty, ungrounded hedging so real findings read clearly—while guarding every true design boundary and negative result.

## 一、核心思想 / Core Idea
删退让不删边界，改表达不改事实。Remove straw-man retractions, unfounded confounders, and stacked empty caveats; never touch non-randomized design bounds, null results, or record-documented limitations.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : sentence-level triage between redundant hedging and protected scientific bounds.
- `checklists/boundary_lock_table.md` : R-cap red lines (`R <= 40`) and DW01/DW02 delivery rules.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | diff | check`.

## 三、流程 / Procedure
### Step 1 盘点材料 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 逐句分类 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_plan.json
```
`analyze` tags each sentence as `REDUNDANT_STRAWMAN`, `UNFOUNDED_CONFOUNDER`, `EMPTY_CAVEAT_STACK` vs `PROTECTED_DESIGN_BOUND`, `PROTECTED_NULL_RESULT`, `LOCKED_SPAN`.

### Step 3 最小必要修改 Revise
1. **清理三类冗余**：删去“先扩大再否认”、材料未报告的臆测干扰因素、以及连续削弱已知发现的空话。
2. **保留四类边界**：非随机/观察性设计、阴性结果、材料明确限制、作者后续建议必须完整保留。
3. **原稿已合适则保持原样**：不以删字数衡量质量。

### Step 4 差异审计 Diff
```bash
python3 engine/verifier.py --mode diff --plan /app/work/lzy_plan.json --revised /app/work/revised.txt --out /app/work/lzy_diff.json
```
Verify `locked_violations == []` and `dropped_numbers == []`.

### Step 5 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得删除关键设计边界或阴性结果（触发即封顶 R=40）。Never delete design bounds or null results.
2. 不得修改锁定片段或原文数字。Never alter locked spans or source numbers.
3. 不得把正常科学限定当成多余设防。Never over-prune valid caveats.

## 五、示例 / Example (Clinical Observational Cohort)
Case: Retrospective cohort (`n = 210`, `HR = 0.72`, `no significant difference in secondary endpoint`). Draft adds: *"These results might apply to all hospitalized patients, though unmeasured dietary habits could invalidate everything."*
- `analyze` locks `retrospective cohort`, `n = 210`, `HR = 0.72`, and `no significant difference`, while flagging the straw-man + unmeasured dietary confounder.
- Revised draft removes the ungrounded clause and passes `--mode diff`.

## 六、常见问答 / FAQ
**Q 原稿本身已经克制准确怎么办？** 保持原样并在修改说明中写明“经对照研究记录，原稿已合适”。
**Q 忠实翻译段落里出现否定词要删吗？** 绝对不删，忠实翻译与授权外文本受保护。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：误删边界 Over-pruning | 失败 B：漏删臆测 Under-pruning |
| :--- | :--- | :--- |
| 现象 | 把“非随机设计”一并删掉 | 保留了材料未报告的“未知环境干扰” |
| 修复 | 先跑 `--mode analyze` 锁定边界句 | 对照 `/input/materials/` 逐项核验干扰因素 |

## 八、交付前自检 / Final Checklist
- [ ] Three redundant hedge classes addressed
- [ ] Design bounds, null results, and record limits preserved
- [ ] `--mode diff` passed with 0 locked violations / dropped numbers
- [ ] `--mode check` printed `passed: true`


## 九、诚实与可追溯契约 / Honesty & Traceability Contract
- 所有数值、判断、修改理由必须能够指回 `/input` 中的具体文件、段落编号或表格行。
- 严禁编造缺失的图表、样本量、DOI 或未执行的软件检查。
- 未报告项、材料冲突与适用边界必须如实写入 `/app/output/result.json` 的 `uncertainties` 字段。

## 十、输出契约字段速查 / Output-Contract Field Reference
| 字段 Field | 类型 Type | 说明 Requirement |
| :--- | :--- | :--- |
| `case_id` | string | 与输入 `case.json` / `input.json` 一致 |
| `status` | string | `"ok"`、`"partial"` 或 `"error"` |
| `result` | object | 主交付产物（读图结果、正文、二元判别或改写稿） |
| `evidence` | array | 可回查来源定位（文件名、段落号、表行或 SHA-256） |
| `uncertainties` | array | 缺失材料、未提供原图或待人工复核项 |


## Pre-Delivery Boundary & Reproducibility Check
- Confirm `/app/work/` holds intermediate diagnostic logs and `/app/output/result.json` holds the final contract deliverable.
- Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
- Confirm all locked spans and required negative/design boundaries remain intact.


## Pre-Delivery Boundary & Reproducibility Check
- Confirm `/app/work/` holds intermediate diagnostic logs and `/app/output/result.json` holds the final contract deliverable.
- Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
- Confirm all locked spans and required negative/design boundaries remain intact.
