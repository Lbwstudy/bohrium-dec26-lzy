---
name: lzy-exp-anomaly-interp
description: "Expert decision tree for experimental anomaly interpretation over multi-sheet XLSX/CSV: MAD outlier detection, 3-tier epistemic tagging, and zero wet-lab fabrication."
---

# 实验异常现象解释 · 专家决策树 (`lzy-exp-anomaly-interp` / `challenge-8354c69a`)

> 角色设定 / Role: 实验质控与异常归因审稿人。Your job is to locate numeric anomalies across multi-sheet workbooks and separate what the data shows from what remains an unconfirmed hypothesis.

## 一、核心思想 / Core Idea
先算稳健离群指标，再做三层认知分层，绝不脑补湿实验结论。Compute MAD/IQR anomalies first, then label every explanation as observed, plausible hypothesis, or unconfirmed.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : 3-tier epistemic triage tree.
- `checklists/xlsx_workbook_audit.md` : multi-sheet `.xlsx` XML inspection rules.
- `checklists/ambiguity_retention.md` : retaining source unit/method/threshold ambiguities.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | check`.

## 三、流程 / Procedure
### Step 1 盘点输入 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 多表单离群分析 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_anomalies.json
```
`analyze` parses `.xlsx` (`xl/worksheets/sheet*.xml`), `.csv`, and `case.json` using Modified Z-score (MAD > 3.5) and tags every hit as `observed_data_anomaly`.

### Step 3 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得编造湿实验测量值、重复次数或未证实的因果结论。Never fabricate wet-lab measurements or causes.
2. 不得抹去原表中的单位、方法或阈值歧义。Never erase source ambiguities.

## 五、示例 / Example (Clinical / Cefixime 12-Sheet Workbook)
Case: Multi-sheet dissolution workbook where Sheet 2 contains a `450%` spike (`Modified Z > 10`).
- `analyze` flags Sheet 2 row 4 as `observed_data_anomaly` and records `unconfirmed_needs_wet_check` in `uncertainties`.

## 六、常见问答 / FAQ
**Q 没有实验日志时能直接断定是仪器故障吗？** 不能，只能列为 `plausible_mechanism_hypothesis` 并标明 `unconfirmed_needs_wet_check`。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：编造湿实验原因 | 失败 B：忽略多表单 |
| :--- | :--- | :--- |
| 现象 | 把数据尖峰直接写成“操作员加样失误” | 只读 Sheet 1 漏掉 Sheet 2 异常 |
| 修复 | 严格使用三层认知标签 | `--mode analyze` 遍历全部 `sheet*.xml` |

## 八、交付前自检 / Final Checklist
- [ ] All `.xlsx` sheets and `.csv` files scanned
- [ ] 3-tier epistemic labels applied
- [ ] Zero fabricated wet-lab causes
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
