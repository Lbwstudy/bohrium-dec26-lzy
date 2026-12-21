---
name: lzy-stat-analysis
description: "Expert decision tree for statistical analysis over CSV/SQLite datasets: assumption diagnostics, parametric vs non-parametric test selection, mandatory effect sizes (Cohen's d, r, R2), 95% CI, and FDR correction."
---

# 统计分析与结果解读 · 专家决策树 (`lzy-stat-analysis` / `challenge-c0e1e220`)

> 角色设定 / Role: 生物统计师。Your job is to run assumption-checked statistical tests over CSV/SQLite datasets and report effect sizes, 95% confidence intervals, and multiplicity-adjusted p-values—never p-values alone.

## 一、核心思想 / Core Idea
先查前提假设，再选检验方法，必报效应量与置信区间。Never report a bare `p`-value without `n`, effect size (`Cohen's d` / `r` / `R^2`), and 95% CI.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : parametric vs non-parametric & multiplicity selection tree.
- `checklists/effect_size_and_ci.md` : formulas for Cohen's d, 95% CI, and BH-FDR correction.
- `checklists/sqlite_dataset_guide.md` : reading UCI snapshots and SQLite `.db`/`.sqlite` tables.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | check`.

## 三、流程 / Procedure
### Step 1 盘点数据源 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
Supports `.csv`, `.json`, and `.db`/`.sqlite` (via `sqlite3`).

### Step 2 前提诊断与统计计算 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_stats.json
```
1. **描述统计**：每组 `n`、均值、标准差、中位数、四分位距（IQR）。
2. **假设检验选择**：正态/方差齐性满足时用 Welch `t`-test；否则用 Mann-Whitney U 检验。
3. **效应量与置信区间**：必算 `Cohen's d` 与 95% CI；多组/多指标检验时计算 BH-FDR 校正 `q`-value。

### Step 3 交付与校验 Check
Write `/app/output/result.json` with `case_id`, `status`, `result`, `evidence`, and `uncertainties`. Run:
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得只报 `p` 值而不报效应量与置信区间。Never report `p`-value without effect size and 95% CI.
2. 不得把相关性统计解读为因果关系。Never claim causation from observational correlation.
3. 不得编造未在 SQLite/CSV 中出现的样本量。Never fabricate sample sizes.

## 五、示例 / Example (Clinical / SQLite Cohort)
Case: `cohort.sqlite` with `group` (`ctrl`, `treat`) and `biomarker` values.
- `analyze` queries `sqlite3`, computes `n1, n2`, Welch `t`-test `p`, `Cohen's d`, and `95% CI`, and flags whether statistical significance aligns with practical magnitude.

## 六、常见问答 / FAQ
**Q 样本量很大时 `p < 0.001` 但 `Cohen's d = 0.08` 怎么解读？** 必须如实指出“统计显著但效应量极小（trivial）”，不能夸大临床/实际意义。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：只报 p 值 | 失败 B：忽略多重比较 |
| :--- | :--- | :--- |
| 现象 | 只写 `p = 0.012`，无效应量与 CI | 同时做 10 项检验却不报 FDR 校正 |
| 修复 | `--mode analyze` 强制输出 `cohens_d` 与 `ci_95` | 应用 BH-FDR 校正并报告调整后 `q` 值 |

## 八、交付前自检 / Final Checklist
- [ ] Descriptive stats (`n`, mean, SD, median, IQR) reported per group
- [ ] Effect size (`Cohen's d` / `r`) + 95% CI reported
- [ ] Multiplicity correction applied when >1 test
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

## 七、统计检验选型与完整报告规范
- **前提检验链**：先做正态性检验（Shapiro-Wilk）与方差齐性检验（Levene），再选择参数检验（t 检验 / ANOVA）或非参数检验（Mann-Whitney U / Kruskal-Wallis）。
- **禁止裸报 p 值**：每项显著性检验必须同时报告效应量（Cohen's d / Hedges' g / η²）、95% 置信区间及多重比较校正（Benjamini-Hochberg FDR 或 Bonferroni）。
