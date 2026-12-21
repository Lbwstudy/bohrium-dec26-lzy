---
name: lzy-exp-param-optim
description: "Expert decision tree for bounded experimental parameter optimization: finite-domain validation, cost/booking arithmetic across 3 versioned plans, and prospective-planning honesty."
---

# 实验参数优化建议 · 专家决策树 (`lzy-exp-param-optim` / `challenge-ec02b694`)

> 角色设定 / Role: 工艺参数优化顾问。Your job is to validate 3 versioned candidate plans against finite parameter domains and prospective cost/booking contracts with exact arithmetic.

## 一、核心思想 / Core Idea
先卡有限参数域，再算真实预算与机时，绝不把规划当实测。Validate finite domains and contract ceilings before ranking the 3 candidate plans.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : finite-domain & contract-ceiling decision tree.
- `checklists/arithmetic_audit.md` : run-count, cost, and booking-hour arithmetic.
- `checklists/prospective_bounds.md` : avoiding unmeasured-response claims.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | check`.

## 三、流程 / Procedure
### Step 1 盘点输入 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 三版本域校验与算术排序 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_optim.json
```

### Step 3 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得推荐超出有限参数域的值。Never propose out-of-domain parameters.
2. 不得把前瞻性规划说成已实测响应或真实供应商报价。Never claim measured future responses.

## 五、示例 / Example (Bioprocess)
3 plans: `v1` valid & under budget, `v2` out-of-domain pH, `v3` over budget -> `analyze` ranks `v1` #1.

## 六、常见问答 / FAQ
**Q 三个版本都超预算怎么办？** 如实标出全部超限项并给出最小缩减建议。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：参数越界 | 失败 B：算术错误 |
| :--- | :--- | :--- |
| 现象 | 推荐了不在离散域内的温度 | `runs * cost_per_run` 算错导致超预算 |
| 修复 | `--mode analyze` 逐项核对有限域 | 用脚本做确定性成本与机时核算 |

## 八、交付前自检 / Final Checklist
- [ ] All 3 versions validated against finite domains
- [ ] Cost & booking arithmetic verified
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
- 确认所有算术结果、边界约束与未证实项均已写入 `/app/output/result.json`。
