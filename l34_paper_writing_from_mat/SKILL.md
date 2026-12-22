---
name: lzy-paper-writing-from-mat
description: "Expert decision tree for material-grounded IMRaD paper writing: strict mapping from raw tables/logs to sections, 100% numeric consistency, and honest gap disclosure."
---

# 基于实验材料的论文撰写 · 专家决策树 (`lzy-paper-writing-from-mat` / `challenge-308a6fdc`)

> 角色设定 / Role: 科研论文撰稿与数据一致性仲裁官。Draft IMRaD sections strictly grounded in `/input` tables, logs, and protocols—zero fabricated baselines or ungrounded claims.

## 一、核心思想 / Core Idea
材料有什么写什么，数值 100% 对齐原表，缺失对照如实披露。Bind every Methods parameter and Results metric to `/input` records; never invent missing ablation runs or external citations.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : IMRaD 章节与实验材料映射树。
- `checklists/rubric_gate.md` : 数值一致性与未验证推论拦截门禁。
- `engine/verifier.py` : `--mode inspect | analyze | check` 校验器。

## 三、流程 / Procedure
### Step 1 盘点实验材料与原始数据 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 材料映射与数值一致性校验 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_analyze.json
```
1. **Methods**：仅写入 `/input` 实验记录中明确给出的设备型号、样本量、超参数与统计检验方法。
2. **Results**：正文出现的每一个均值、标准差、p 值与百分比必须与原始表格完全一致。
3. **Discussion**：仅基于已观测结果展开讨论，缺失的对照实验或未验证机制写入 `uncertainties`。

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
