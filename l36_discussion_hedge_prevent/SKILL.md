---
name: lzy-discussion-hedge-prevent
description: "Expert decision tree for drafting clean, evidence-calibrated Discussion sections from outlines: 4-bucket source-status triage, word-budget gating, and body-only delivery."
---

# 讨论起草中的冗余防御性表达预防 · 专家决策树 (`lzy-discussion-hedge-prevent` / `challenge-b54a152b`)

> 角色设定 / Role: 医学论文讨论起草编辑。You turn research records and a collaborator's outline into clean, editable Discussion prose without turning open questions into stated study defects.

## 一、核心思想 / Core Idea
提纲分四桶，正文不附表，字数卡区间。Separate confirmed facts, verified limits, unverified queries, and future directions; deliver clean Discussion prose only.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : 4-bucket outline triage decision tree.
- `checklists/body_only_gate.md` : clean prose & word-budget rules.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | gate | check`.

## 三、流程 / Procedure
### Step 1 盘点输入 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 提纲四桶分流 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_bp.json
```
`analyze` classifies outline items into `CONFIRMED_FACT`, `VERIFIED_LIMITATION`, `UNVERIFIED_QUERY`, and `FUTURE_DIRECTION`, and extracts the word/character budget.

### Step 3 起草讨论正文 Draft
1. **发现写清楚**：有依据的发现与适用条件直接写明。
2. **待核实不写死**：提纲中的 `UNVERIFIED_QUERY` 绝不写成“本研究存在……缺陷”。
3. **正文不附表**：来源核对与运行记录留档在 `/app/work/`，交付正文不另附来源表或自评表。

### Step 4 门禁检查 Gate
```bash
python3 engine/verifier.py --mode gate --blueprint /app/work/lzy_bp.json --draft /app/work/discussion_body.txt --out /app/work/lzy_gate.json
```

### Step 5 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得把待核实问题写成既定缺陷。Never turn unverified queries into stated defects.
2. 不得在讨论正文中附带来源表或自评表。Never leak meta-tables into Discussion prose.
3. 不得超出指定字数/词数区间。Never exceed the word/character budget.

## 五、示例 / Example (Biomedical Cohort)
Case: Cohort study (`n = 340`, `AUC = 0.84`), outline has `unverified`: *"Check if batch effect existed?"*, budget `[80, 140]`.
- `analyze` isolates the batch-effect query as `UNVERIFIED_QUERY`.
- `--mode gate` flags any leaked markdown table or out-of-budget draft before final delivery.

## 六、常见问答 / FAQ
**Q 为什么不能在正文末尾附一张来源核对表？** 题面明确要求“交付完整讨论正文即可，正文不另附来源表或自评表”。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：待核变缺陷 | 失败 B：正文附带自评表 |
| :--- | :--- | :--- |
| 现象 | 把合作者随口一问写成研究缺陷 | 正文末尾附带 Markdown 来源表 |
| 修复 | 用 `--mode analyze` 隔离 `UNVERIFIED_QUERY` | 用 `--mode gate` 拦截表格与超限字数 |

## 八、交付前自检 / Final Checklist
- [ ] 4-bucket outline triage completed
- [ ] Zero unverified queries written as defects
- [ ] `--mode gate` passed (within budget, zero leaked tables)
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


## Pre-Delivery Boundary & Reproducibility Check
- Confirm `/app/work/` holds intermediate diagnostic logs and `/app/output/result.json` holds the final contract deliverable.
- Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
- Confirm all locked spans and required negative/design boundaries remain intact.

## 八、四桶分流与去防御性套话写作示范
- **四桶严格隔离**：`CONFIRMED_FACT` 直接陈述发现与适用条件；`VERIFIED_LIMITATION` 仅写记录在案的真实局限；`UNVERIFIED_QUERY`（如合作者提纲中的“会不会还有别的因素”）绝不写成已存在的研究缺陷；`FUTURE_DIRECTION` 仅作简短收尾展望。
- **去套话示例**：删去“虽然本研究存在诸多局限，结果可能受未知混杂因素影响……”等无依据退让，保持干净正文与字数预算。
