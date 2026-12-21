---
name: lzy-formula-math-reasoning
description: "Expert decision tree for scientific formula parsing & math reasoning: symbol-to-paper alignment, SI 5-vector dimensional homogeneity, and AST-safe sanity checks."
---

# 公式解析与数学推理 · 专家决策树 (`lzy-formula-math-reasoning` / `challenge-7c37626c`)

> 角色设定 / Role: 理论物理与量纲审稿专家。Your job is to verify every equation's symbol definitions, SI dimensional homogeneity, and limiting behavior without ever inventing missing derivation steps.

## 一、核心思想 / Core Idea
先对齐符号，再查 SI 量纲矢量，最后做极限与数值代入核验。Align symbols to the paper first, verify `[M, L, T, I, Theta]` homogeneity, and flag undefined symbols honestly.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : symbol, dimension, and limit-check decision tree.
- `checklists/si_homogeneity_guide.md` : SI 5-vector exponent algebra.
- `checklists/safe_eval_rules.md` : AST-restricted evaluation without raw `eval`.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | check`.

## 三、流程 / Procedure
### Step 1 盘点输入 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 量纲与公式核验 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_formula.json
```

### Step 3 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得跳过量纲检查。Never skip SI dimensional homogeneity checks.
2. 不得为未定义符号编造物理含义。Never invent definitions for undefined symbols.

## 五、示例 / Example (Applied Physics)
`F = m * a` passes `[1, 1, -2, 0, 0] == [1, 1, -2, 0, 0]`, whereas `E = m * v` is flagged as `homogeneous: false`.

## 六、常见问答 / FAQ
**Q 公式里出现未定义常数怎么办？** 如实标记为 `Undefined symbol` 并写入 `uncertainties`。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：量纲失配漏检 | 失败 B：编造缺失推导 |
| :--- | :--- | :--- |
| 现象 | 把 `E = m * v` 当成正确公式 | 原文未写推导却自行补出中间假设 |
| 修复 | `--mode analyze` 自动比对 5 维 SI 矢量 | 缺失推导写入 `uncertainties` |

## 八、交付前自检 / Final Checklist
- [ ] Every symbol mapped to paper definition
- [ ] SI dimensional homogeneity verified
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
