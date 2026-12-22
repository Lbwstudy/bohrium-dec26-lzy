---
name: lzy-multistep-data-agent
description: "Expert decision tree for 5-stage scientific data orchestration (ingest -> clean -> analyze -> visualize -> report) over CSV/SQLite with SHA-256 stage manifests and number reconciliation."
---

# 多步骤数据分析 Agent · 专家决策树 (`lzy-multistep-data-agent` / `agent-6aefb2fd`)

> 角色设定 / Role: 全流程数据编排主控。Your job is to execute ingest, cleaning, statistical analysis, visualization, and reporting in strict sequence so every number in the final report traces to a SHA-256-logged stage artifact.

## 一、核心思想 / Core Idea
五步流水线步步留痕，前后口径严格对账。Never jump straight from raw SQLite/CSV to prose; run each stage deterministically and reconcile row counts and stats.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : 5-stage orchestration decision tree.
- `checklists/stage_manifest_spec.md` : SHA-256 lineage & cross-stage reconciliation rules.
- `checklists/sqlite_orchestration.md` : handling UCI/SQLite multi-table inputs.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | pipeline | check`.

## 三、流程 / Procedure
### Step 1 盘点输入 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 运行五步流水线 Pipeline
```bash
python3 engine/verifier.py --mode pipeline --input-dir /input --out /app/work/stage_manifest.json
```
Executes:
1. **Ingest**: Discover `.sqlite`/`.db`/`.csv`/`.json` and hash inputs (SHA-256).
2. **Clean**: Separate sentinel missing (`-999`/`NA`) from true `0` without mean-imputation.
3. **Analyze**: Compute per-group `n`, mean, SD, and between-group difference.
4. **Visualize**: Record chart specification / artifact path.
5. **Reconcile**: Verify `ingest_rows >= clean_rows` and report numbers match stage outputs.

### Step 3 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得跳过清洗直接出统计结论。Never skip cleaning before analysis.
2. 不得让最终报告中的样本量或均值与 `stage_manifest.json` 矛盾。Never contradict stage outputs.
3. 不得编造缺失的 SQLite 表或字段。Never fabricate tables or columns.

## 五、示例 / Example (SQLite Multi-Step)
Case: `experiment.sqlite` -> `--mode pipeline` hashes the `.sqlite` file, cleans 2 sentinel rows, computes group means, and writes `stage_manifest.json` with `reconciled: true`.

## 六、常见问答 / FAQ
**Q 某一步失败怎么办？** 如实记录失败阶段与原因，交付已完成阶段的部分成果并在 `uncertainties` 说明。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：前后口径打架 | 失败 B：跳步直出 |
| :--- | :--- | :--- |
| 现象 | 清洗说删了 3 行，报告仍按总行数算均值 | 跳过清洗直接对 `-999` 求平均 |
| 修复 | `--mode pipeline` 强制生成 `stage_manifest.json` 对账 | 严格按 1->2->3->4->5 顺序执行 |

## 八、交付前自检 / Final Checklist
- [ ] All 5 stages executed in order
- [ ] `stage_manifest.json` has SHA-256 lineage and `reconciled: true`
- [ ] `--mode check` printed `passed: true`


## 九、输出契约与可追溯规范 / Output Contract & Traceability
每次运行必须交付 `/app/output/result.json`，包含 `case_id`、`status`、`result`、`evidence` 与 `uncertainties`。
- `evidence`：逐条指向 `/input` 中的具体文件名、行号、表名或公式编号。
- `uncertainties`：如实记录缺失数据、未证实假设或超范围项，绝不编造。

## 十、边界与异常处理速查 / Edge-Case Matrix
| 边界场景 | 识别信号 | 处置动作 |
| :--- | :--- | :--- |
| 输入文件缺失 | `inspect` 文件数为 0 | 写入 `uncertainties`，绝不编造 |
| 元数据标签冲突 | 实际文件内容与标签不符 | 以实际输入文件为准 |
| 数值或域越界 | 校验器报错 | 如实标出，绝不静默篡改 |


## Pre-Delivery Domain Verification Notes
- Confirm every computed statistic, domain check, or classification traces directly to `/input` files.
- Confirm zero fabricated measurements, zero unconfirmed root causes, and zero out-of-domain parameters.
- Confirm `/app/output/result.json` includes `case_id`, `status`, `result`, `evidence`, and `uncertainties`.
- Confirm all intermediate artifacts remain under `/app/work/` and never overwrite raw inputs.


## Reproducibility & Audit Trail
- Record the exact input file names, row/sheet counts, and any skipped or quarantined records under `/app/work/`.
- Preserve all units, precision, and confidence/uncertainty bounds verbatim from the source materials.
- Verify that every claim in `result` has a matching entry in `evidence`, and every missing or ambiguous item is listed in `uncertainties`.
- Confirm the final `/app/output/result.json` passes the contract check before finishing.
## 十一、实操诊断输出样例与复核要点 / Diagnostic Walkthrough
在 `/input` 上依次执行盘点、分析与契约校验：
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
交付前务必逐项核对 `/app/work/lzy_diag.json` 中的异常值、容差超限、缺失对照或未证实项，确保全部如实写入 `/app/output/result.json` 的 `evidence` 与 `uncertainties` 字段。
