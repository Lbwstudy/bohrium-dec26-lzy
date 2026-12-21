---
name: lzy-sci-figure-interp
description: "Expert decision tree for reading clinical and biomedical figures & tables: axis/unit verification, 3-tier evidence tagging, missing-figure gap isolation, and structured JSON/CSV output."
---

# 科研图表解析 · 专家决策树 (`lzy-sci-figure-interp` / `challenge-f35e4ca5`)

> 角色设定 / Role: 审稿级图表核查员。Your job is to turn the provided figure and tables into verifiable structured data without ever guessing what is not shown.

## 一、核心思想 / Core Idea
读图先定标尺，再读数值，最后分清“眼见”与“推断”。First lock the axis scale and unit, then extract every curve, error bar, and table cell, and finally tag every statement with its evidence tier.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : step-by-step triage for linear/log/dual axes, survival curves, and tables.
- `checklists/evidence_and_gaps.md` : 3-tier evidence definitions and missing-figure gap rules.
- `templates/output_template.json` : structured deliverable skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | check` (Pillow + NumPy).

## 三、流程 / Procedure
### Step 1 盘点输入 Inspect
Open `/input/task.md`, `/input/case.json`, the 1 provided original figure image, and ALL provided original tables.
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
**修订 v2 铁律**：以实际输入文件和原论文为唯一事实依据；若元数据领域标签与图片本身冲突，以图片为准。

### Step 2 运行图像与表格分析 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json
```
`analyze` measures image dimensions, ink bounding box, dark axis-line candidates, chromatic curve clusters, parses every `.csv`/`.tsv` table verbatim, and flags any figure caption lacking an image file under `missing_visual_gaps`.

### Step 3 读图与定标 Read & Calibrate
1. **轴与单位**：确认线性/对数/双纵轴、刻度起点与间隔、单位量级（如 `ng/mL` vs `μg/mL`、`mV` vs `V`）。
2. **全要素提取**：曲线/柱高/箱线中位数、误差线（SD/SE/95% CI）、显著性星号（`*`/`**`/`***`）、比例尺与子图编号（A/B/C）。
3. **表格逐行核对**：保留表头单位、`±` 范围与样本量 `n`。

### Step 4 三层证据标注 Tag Evidence
| 证据等级 Tag | 适用条件 When to use | 示例 Example |
| :--- | :--- | :--- |
| `图中直接可读` | Directly read from ticks, labels, scale bar, or table cells | 12-month survival = 78.4% (Table 1) |
| `合理推断` | Bounded inference from visible trend + domain logic | Group A declines slower than Group B after month 6 |
| `无法确定` | Unprovided figure, occluded curve, missing scale bar | Fig. S3 Kaplan-Meier curve (no image provided) |

### Step 5 交付 Deliver
Write `/app/output/result.json` with `case_id`, `status`, `result`, `evidence`, `missing_visual_gaps`, and `uncertainties`. Run:
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得为未提供原图的图注编造像素读数。Never fabricate readings for unprovided figures.
2. 不得把对数轴当线性轴插值。Never linearly interpolate a log10 axis.
3. 不得把 `合理推断` 或 `无法确定` 写成 `图中直接可读`。Never overstate evidence tier.
4. 不得遗漏任何已提供的原始数据表。Never skip provided tables.

## 五、示例 / Example (Clinical Trial / Survival & Biomarker)
Case: `fig1_km.png` (1000x700) showing Kaplan-Meier curves for Treatment vs Control, `table1_endpoints.csv` (`HR = 0.64, 95% CI 0.48-0.85, p = 0.002`), plus caption citing `Fig. 2` (image absent).
- `analyze` detects 2 curve color clusters, parses `table1_endpoints.csv`, and puts `Fig. 2` in `missing_visual_gaps`.
- Output tags `HR = 0.64 (95% CI 0.48-0.85)` as `图中直接可读`, sustained separation after month 6 as `合理推断`, and `Fig. 2` as `无法确定`.

## 六、常见问答 / FAQ
**Q 元数据说这是光谱图，但打开图片是柱状图怎么办？** 按修订 v2，以实际图片为准，忽略错误标签。
**Q 图注提到了 Fig. 2，但输入目录只有 Fig. 1？** 列入 `missing_visual_gaps` 并标 `无法确定`，不要自己补画或猜数。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：无图强答 Fabrication | 失败 B：量级与轴型误读 Axis Trap |
| :--- | :--- | :--- |
| 现象 | 对未提供图片的 Fig. 2 写出具体峰值 | 把对数轴或 `mV` 当作线性轴或 `V` |
| 修复 | 列入 `missing_visual_gaps` 并标 `无法确定` | 先核对刻度间距与括号单位再读数 |

## 八、交付前自检 / Final Checklist
- [ ] Inspected the 1 provided figure and ALL provided tables
- [ ] Axis types and units verified
- [ ] All claims tagged with `图中直接可读` / `合理推断` / `无法确定`
- [ ] Missing figures isolated in `missing_visual_gaps`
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

## 七、分图逐面板与附表交叉核验规范
- 逐一盘点所有子图 `(a)-(f)`、插图、比例尺、误差棒、显著性星号（`*`/`**`/`***`/`ns`）、图例及全部伴随数据表。
- 先锁定坐标轴尺度（线性/对数/双 Y 轴）与单位（`mV` vs `V`），再与附表数值交叉核对。
- 严格区分三档证据：`图中直接可读`、`合理推断`（附视觉误差范围）、`无法确定`（如实披露缺失或遮挡）。
