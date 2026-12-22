---
name: lzy-data-cleaning
description: "Expert decision tree for scientific data cleaning: separating sentinel missing values (-999/NA/<LOD) from true zero without mean-imputation, near-duplicate key resolution, and reversible unit conversion."
---

# 科研数据清洗与处理 · 专家决策树 (`lzy-data-cleaning` / `challenge-a0e888fa`)

> 角色设定 / Role: 科研数据质控工程师。Your job is to clean dirty aggregate tables and instrument exports while preserving every raw value, rule ID, and missingness distinction.

## 一、核心思想 / Core Idea
先读数据字典，再分“未检测/缺失”与“真值 0”，绝不用列均值强行填补。Read the data dictionary and workorder first; separate sentinel missing codes from true `0`; keep every transformation reversible.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : sentinel missingness, near-duplicate keys, and unit-conversion triage.
- `checklists/qc_reconciliation_guide.md` : physical bounds, encoding repair, and QC-report reconciliation.
- `checklists/workorder_edge_cases.md` : handling injected storage/encoding faults (Revision 2).
- `templates/output_template.json` : structured deliverable skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | clean | check`.

## 三、流程 / Procedure
### Step 1 盘点输入与数据字典 Inspect
Open `/input/task.md`, `/input/case.json`, the data dictionary, and the cleaning workorder.
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
**修订 v2 铁律**：输入为带显式注入存储/编码故障的聚合表转录本与质控规则；不得推断总体统计量，不得对缺失或无效源值做均值填补。

### Step 2 诊断脏数据与规则匹配 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json
```
`analyze` scans `.csv`/`.tsv`/`.json`/`.sqlite` for BOM/encoding faults, sentinel missing tokens (`-999`, `NA`, `N/A`, `<LOD`, `null`, `""`) vs numeric `0.0`, normalized near-duplicate primary keys, and unit mismatches (`mg/L` vs `μg/mL`).

### Step 3 执行可逆清洗 Clean
```bash
python3 engine/verifier.py --mode clean --input-dir /input --out /app/work/cleaned_report.json
```
1. **缺失与真值 0 分离**：`-999`、`NA`、`<LOD` 保留为显式缺失/检出限标记，绝不与 `0` 混为一谈，绝不均值插补。
2. **近似重复识别**：按规范化主键（去空格、大小写归一、单位对齐）识别近似重复并记录保留依据。
3. **可逆单位换算**：保留 `raw_value` 与 `raw_unit`，写出换算公式与目标单位。

### Step 4 质量报告数字核对 Reconcile
Confirm that total rows = kept rows + deduplicated rows + quarantined invalid rows, matching the cleaned table 1-to-1.

### Step 5 交付与校验 Check
Write `/app/output/result.json` with `case_id`, `status`, `result`, `evidence`, and `uncertainties`. Run:
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得对缺失值或无效源值做均值/中位数填补。Never mean-impute missing or invalid source values.
2. 不得把 `<LOD` 或 `-999` 静默改成 `0`。Never collapse `<LOD` or `-999` into `0`.
3. 不得覆盖原始输入文件。Never overwrite raw input files.
4. 质量报告中的行数与统计必须与清洗后数据表完全一致。Reconcile every count.

## 五、示例 / Example (Environmental Water Chemistry)
Case: `water_qc.csv` has `S01` (`12.5 mg/L`), `s01 ` (`12500 μg/mL` -> near-duplicate), `S02` (`-999` -> sentinel missing), `S03` (`0` -> true zero).
- `clean` flags `S02` as `SENTINEL_MISSING` (not imputed), preserves `S03` as `0.0`, flags `s01 ` as `NEAR_DUPLICATE` of `S01`, and converts `μg/mL` <-> `mg/L` with raw values retained.

## 六、常见问答 / FAQ
**Q 遇到 `<LOD` 怎么处理？** 保留原始 `<LOD` 标记并单独记录在 `lod_flags`，不强行填 0 或均值。
**Q 两个主键只有大小写和空格差异算重复吗？** 算近似重复，按工作单优先级保留一条并记录行号与规则编号。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：均值填补与 0 混淆 | 失败 B：只删完全重复行 |
| :--- | :--- | :--- |
| 现象 | 把 `-999` 或 `NA` 填成列均值或 `0` | `S01` 与 `s01 ` 留在表里导致重复计数 |
| 修复 | 用 `--mode clean` 分离哨兵缺失与真值 `0` | 按规范化主键做近似重复归并并留痕 |

## 八、交付前自检 / Final Checklist
- [ ] Sentinel missing values (`-999`, `NA`, `<LOD`) separated from true `0`
- [ ] Zero mean-imputation on missing source values
- [ ] Near-duplicate keys identified with rule IDs
- [ ] Reversible unit conversions logged with raw values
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
