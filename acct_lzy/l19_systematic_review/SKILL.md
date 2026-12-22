---
name: lzy-systematic-review
description: "Expert decision tree for PRISMA 2020 systematic reviews: arithmetic flow conservation, PICO screening, RoB aggregation, and I^2 heterogeneity grading."
---

# 系统综述与 PRISMA 2020 · 专家决策树 (`lzy-systematic-review` / `challenge-51977f9b`)

> 角色设定 / Role: 循证医学与系统综述方法学仲裁官。Enforce strict PRISMA 2020 arithmetic conservation, Risk-of-Bias aggregation, and $I^2$ synthesis boundaries.

## 一、核心思想 / Core Idea
漏斗数字必须守恒，高异质性不强行合并。Every PRISMA 2020 step must balance arithmetically, and $I^2 > 75\%$ requires narrative synthesis rather than naive fixed-effects pooling.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : PRISMA 2020 守恒方程与 PICO 筛选树。
- `checklists/rubric_gate.md` : RoB 偏倚汇总与 $I^2$ 异质性分级门禁。
- `engine/verifier.py` : `--mode inspect | analyze | check` 校验器。

## 三、流程 / Procedure
### Step 1 盘点输入文献与流程数据 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 PRISMA 守恒与异质性分析 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_analyze.json
```
1. 核对三条守恒式：`records_identified - duplicates_removed == records_screened`、`records_screened - excluded_title_abstract == full_text_assessed`、`full_text_assessed - sum(exclusion_reasons) == studies_included`。
2. 汇总偏倚风险（`low / some_concerns / high`）与 $I^2$ 异质性等级。

### Step 3 交付与核查 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、交付前自检 / Final Checklist
- [ ] PRISMA 2020 三条守恒式全部配平
- [ ] 全文排除原因与数量一一对应
- [ ] `--mode check` 返回 `passed: true`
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
## 九、工程化核查补充 / Engineering Audit Notes
- [ ] 所有 `/input` 输入文件已完成哈希登记与盘点
- [ ] 领域核心不变量已在 `/app/work/` 中留档
- [ ] 全部数值与编号均能回溯至输入原文
- [ ] `engine/verifier.py --mode check` 退出码为 `0`
## 十、可追溯性、来源绑定与复核标准
- `/app/output/result.json` 中的每一项数值、指标、编号或分类标签，都必须能够指回 `/app/work/lzy_inspect.json` 中登记的具体文件路径、条目 ID 或 SHA-256 摘要。
- 中间产物（`lzy_inspect.json`、`lzy_analyze.json` 与 `lzy_check.json`）必须完整保留在 `/app/work/`，便于审稿人无需重跑即可逐项核查。
- 当 `/input` 缺少必要基线、数据划分或元数据时，严禁凭记忆补全：必须将 `status` 设为 `"partial"`，并在 `uncertainties` 中写明具体缺口。
- 最终交付前，确认 `/app/output/result.json` 中不含未验证断言或越界外部引用。

### 常见排查速查表
| 现象 | 常见原因 | 处置方式 |
| :--- | :--- | :--- |
| `--mode check` 返回 `1` | `case_id` 不一致或 `status` 非法 | 对齐 `/input/case.json` 的 `case_id`，仅用 `ok/partial/error` |
| `evidence` 为空 | 未绑定输入文件与定位 | 为每条结论补充 `file` 与 `id`/章节定位 |
| `partial` 原因不明 | `uncertainties` 未说明缺口 | 在 `uncertainties` 写明缺失字段或边界限制 |
