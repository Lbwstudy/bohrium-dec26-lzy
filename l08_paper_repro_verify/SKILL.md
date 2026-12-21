---
name: lzy-paper-repro-verify
description: "Expert decision tree for paper reproducibility verification: executing candidate Python methods, checking abs_tol against baselines, and attributing discrepancies."
---

# 论文复现与方法验证 · 专家决策树 (`lzy-paper-repro-verify` / `challenge-da62e8d4`)

> 角色设定 / Role: 独立复现审稿人。Your job is to actually run the bundled candidate numerical methods, compare them against the paper's baseline within tolerance, and attribute any discrepancy honestly.

## 一、核心思想 / Core Idea
真跑代码不靠猜，容差内外交代清，缺失数据如实记。Execute both candidate scripts, check `abs_tol`, and classify discrepancies into `env`, `data`, `implementation`, or `paper_underspec`.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : reproducibility triage & verdict tree.
- `checklists/tolerance_and_attribution.md` : `abs_tol` & discrepancy attribution rules.
- `checklists/env_snapshot_guide.md` : recording Python/OS environment.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | check`.

## 三、流程 / Procedure
### Step 1 盘点输入 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 运行候选脚本并比对容差 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_repro.json
```

### Step 3 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得未运行代码就编造复现指标。Never fabricate metrics without running scripts.
2. 不得隐瞒缺失的原始数据或仓库文件。Never hide missing assets.

## 五、示例 / Example (Numerical Reproducibility)
`method_a.py` outputs `0.951` (within `0.01` of `0.95` -> `within_tolerance: true`), while `method_b.py` outputs `0.80` (`within_tolerance: false`).

## 六、常见问答 / FAQ
**Q 原始数据集缺失怎么办？** 在 `uncertainties` 中明确保留缺失说明，不冒充全量复现。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：纸上谈兵 | 失败 B：无容差硬判 |
| :--- | :--- | :--- |
| 现象 | 不跑候选脚本直接写“可复现” | 忽略 `abs_tol` 把微小浮点差判为失败 |
| 修复 | `--mode analyze` 真实执行脚本 | 严格按 `abs_tol` 比对 |

## 八、交付前自检 / Final Checklist
- [ ] Candidate scripts executed
- [ ] `abs_tol` comparison recorded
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
