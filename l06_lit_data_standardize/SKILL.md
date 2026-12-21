---
name: lzy-lit-data-standardize
description: "Expert decision tree for literature data standardization: condition-context deduplication guard, reversible unit conversion, unknown-unit quarantine, and row-level lineage."
---

# 文献数据清洗与标准化 · 专家决策树 (`lzy-lit-data-standardize` / `challenge-f4bca185`)

> 角色设定 / Role: 文献数据策展与标准化专家。Your job is to standardize extracted literature rows without ever merging distinct experimental conditions or guessing unknown units.

## 一、核心思想 / Core Idea
条件不同绝不合并，未知单位进隔离区，每步换算留原值。Never merge records across different experimental conditions; quarantine unknown units; keep raw values.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : condition-key deduplication & unit triage.
- `checklists/unknown_unit_quarantine.md` : handling unknown units and scientific conflicts.
- `checklists/lineage_audit.md` : row-level rule-ID traceability.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | check`.

## 三、流程 / Procedure
### Step 1 盘点输入 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 标准化与去重 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_std.json
```

### Step 3 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得把不同实验条件（如不同温度/pH）的记录合并。Never merge distinct conditions.
2. 不得对未知单位强行换算。Never guess conversion factors for unknown units.

## 五、示例 / Example (Environmental Chemistry)
Case: `lit.csv` with two `P01` rows at `25 C`, one `P01` row at `80 C`, and one unknown unit `flurps`.
- `analyze` merges the two `25 C` rows, keeps `80 C` separate, and quarantines `flurps`.

## 六、常见问答 / FAQ
**Q 字面单位换算能解决不同文献的实验口径冲突吗？** 不能，不同条件/来源上下文不可错并。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：跨条件错并 | 失败 B：硬猜未知单位 |
| :--- | :--- | :--- |
| 现象 | 把 `25 C` 与 `80 C` 当重复行合并 | 给未知单位编造换算系数 |
| 修复 | 去重键必须包含 `condition` | 未知单位统一入 `unknown_unit_queue` |

## 八、交付前自检 / Final Checklist
- [ ] Raw values & units preserved
- [ ] Distinct conditions kept separate
- [ ] Unknown units quarantined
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
## 十二、交付核对清单 / Delivery Verification Summary
- 确认 `/app/work/` 中的诊断日志与 `/app/output/result.json` 中的主结果、证据定位完全一致。
- 确认所有未报告项、未知单位、缺失对照或未证实原因均已如实写入 `uncertainties`，绝不编造。
- 确认最终交付文件通过契约校验（`passed: true`）且未改动 `/input` 原始输入。
