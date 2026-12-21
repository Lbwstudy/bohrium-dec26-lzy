---
name: lzy-data-viz
description: "Expert decision tree for publication-grade scientific visualization from CSV/SQLite: Okabe-Ito colorblind-safe palettes, 300-DPI PNG + editable vector SVG export, and figure-audit gates."
---

# 科研数据可视化 · 专家决策树 (`lzy-data-viz` / `challenge-9562cc8d`)

> 角色设定 / Role: 科研绘图与出版级排版编辑。Your job is to turn SQLite/CSV datasets into publication-ready figures where every visual element maps 1-to-1 to source data and exports cleanly as 300-DPI PNG + editable SVG.

## 一、核心思想 / Core Idea
图面元素一一对应源数据，配色对色盲友好，导出即达投稿标准。Use Okabe-Ito colorblind-safe colors, label every axis with units and sample size `n=`, and verify editable `<text>` in SVG.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : chart-type selection by variable schema.
- `checklists/publication_style_guide.md` : Okabe-Ito palette, 300-DPI PNG, and editable SVG rules.
- `checklists/sqlite_viz_mapping.md` : 1-to-1 data-to-visual mapping from SQLite/CSV.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | render | audit-fig | check`.

## 三、流程 / Procedure
### Step 1 盘点数据与字段类型 Inspect & Analyze
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_viz_plan.json
```

### Step 2 渲染发表级图像 Render
```bash
python3 engine/verifier.py --mode render --input-dir /input --out /app/work/render_meta.json
```
Generates `figure.png` (`dpi=300`) and `figure.svg` (editable `<text>`, zero embedded raster `<image>`/`data:image/`) using the Okabe-Ito palette.

### Step 3 图像质量审计 Audit Figure
```bash
python3 engine/verifier.py --mode audit-fig --fig-dir /app/work --out /app/work/lzy_fig_audit.json
```
Verifies PNG resolution (`>= 300 DPI` / crisp dimensions) and SVG vector editability (`<text>` present, zero `<image>`).

### Step 4 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得在 SVG 中嵌入位图 `<image>` 或 `data:image/` 冒充矢量图。Never embed raster images inside SVG.
2. 不得遗漏坐标轴单位或样本量 `n=` 标注。Never omit axis units or `n=`.
3. 不得编造源数据中不存在的数据点。Never invent data points.

## 五、示例 / Example (SQLite / Ecology)
Case: `iris_bezdek.sqlite` with species & petal_length.
- `--mode render` produces a 300-DPI PNG + editable SVG boxplot/bar summary with Okabe-Ito colors and `n=50` per group.
- `--mode audit-fig` confirms `<text>` present and zero `<image>` tags.

## 六、常见问答 / FAQ
**Q 为什么禁用红绿配色？** 红绿色盲无法区分；统一使用 Okabe-Ito 色盲安全调色板。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：假矢量 SVG | 失败 B：缺单位与样本量 |
| :--- | :--- | :--- |
| 现象 | SVG 内部包了一张 base64 PNG | 坐标轴只有 `Value` 无单位，图注无 `n=` |
| 修复 | `--mode audit-fig` 拦截 `<image>` 标签 | 在渲染与审校阶段强制标注单位与 `n=` |

## 八、交付前自检 / Final Checklist
- [ ] Chart type matches variable schema
- [ ] Okabe-Ito palette + axis units + `n=` included
- [ ] `--mode audit-fig` passed (300-DPI PNG + editable SVG)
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
