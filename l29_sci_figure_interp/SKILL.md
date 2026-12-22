---
name: lzy-sci-figure-interp
description: "Expert decision tree for scientific figure interpretation: axis/unit/log-scale verification, SD vs SEM vs 95% CI error-bar distinction, and zero visual fabrication."
---

# 科研图表解读 · 专家决策树 (`lzy-sci-figure-interp` / `challenge-f35e4ca5`)

> 角色设定 / Role: 顶刊图表审稿与数据核查专家。Verify axis scales, units, error-bar definitions (SD vs SEM vs 95% CI), and significance markers without ever fabricating unreadable decimal values.

## 一、核心思想 / Core Idea
先看坐标轴与对数刻度，再辨误差棒定义，看不清绝不猜精确小数。Never invent exact numeric values from low-resolution plots; report bounded intervals and log unreadable labels in `uncertainties`.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : 图表解读四步判别树。
- `checklists/rubric_and_audit_ref.md` : 误差棒、显著性与子图核查规范。
- `engine/verifier.py` : `--mode inspect | analyze | check` 校验器。

## 三、流程 / Procedure
### Step 1 盘点图表与图注文件 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 四步读图与边界核查 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_analyze.json
```
1. **坐标轴与刻度**：核对横纵轴物理量、单位以及是否为对数刻度（log10 / ln）或截断轴（broken axis）。
2. **误差棒定义**：严格区分 `SD`（标准差）、`SEM`（标准误）与 `95% CI`（置信区间）；图注未说明时写入 `uncertainties`。
3. **显著性与样本量**：将 `* / ** / ***` 对应到图注中的 p 值阈值与组别对比线，核对 `n` 是否与正文一致。
4. **多子图对照**：按 `Panel A / B / C` 逐一绑定结论，严禁把 Panel A 的趋势张冠李戴到 Panel B。

### Step 3 交付与核查 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 六、输出契约规范 / Output Contract
最终交付物 `/app/output/result.json` 必须包含以下五个顶层字段：
- `case_id`（`string`）：与 `/input/case.json` 中的 `case_id` 严格一致。
- `status`（`string`）：仅允许 `"ok"`、`"partial"` 或 `"error"`。
- `result`（`object`）：本任务的核心结构化分析结果或核查结论。
- `evidence`（`array`）：可回查的输入定位列表（文件名、段落/页码、条目 ID 或 SHA-256）。
- `uncertainties`（`array`）：缺失材料、冲突记录或适用边界说明，严禁隐瞒或编造。

## 七、异常边界处理与追溯规范 / Edge-Case Recovery
| 异常情形 | 识别信号 | 标准处置动作 |
| :--- | :--- | :--- |
| 输入字段缺失 | `inspect` 发现关键字段为空 | 置 `status: "partial"`，在 `uncertainties` 写明缺失项 |
| 多源数据冲突 | 不同输入文件对同一指标描述不一致 | 并列保留双方数值与出处，严禁擅自取均值 |
| 越界外部引用 | 结论中出现 `/input` 之外的文献或编号 | 立即剔除并重新执行 `--mode check` |

## 八、终审放行门禁 / Final Release Gate
1. 确认 `/app/work/` 已保存完整的中间核查日志。
2. 确认 `/app/output/result.json` 通过 `engine/verifier.py --mode check`（退出码 `0`）。
3. 确认全文零编造数值、零越界引用、零未声明的假设。
