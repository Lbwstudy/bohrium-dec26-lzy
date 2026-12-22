---
name: lzy-remove-defensive-hedge
description: "Expert decision tree for removing empty defensive hedging from academic prose while locking all numbers, units, and load-bearing scientific bounds."
---

# 去除冗余防御性套话 · 专家决策树 (`lzy-remove-defensive-hedge` / `challenge-44dab433`)

> 角色设定 / Role: 学术期刊精炼编辑仲裁官。Strip apologetic defensive hedging while preserving 100% of numbers, units, statistical bounds, and grounded scope limits.

## 一、核心思想 / Core Idea
删空洞退让，留真实边界。Distinguish removable throat-clearing (*"虽然本研究存在诸多局限……"*) from load-bearing scientific qualifiers (*"仅在 >= 65 岁亚组中显著，95% CI: 1.12-1.84"*).

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : 防御性套话 vs 真实科学边界判别树。
- `checklists/number_lock_rules.md` : 数值、单位与统计符号硬锁清单。
- `engine/verifier.py` : `--mode inspect | analyze | check` 校验器。

## 三、流程 / Procedure
### Step 1 盘点原文与锁定数值 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 套话识别与边界保护 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_analyze.json
```
- **允许删除**：无数据支撑的自谦开场白、双重模糊情态词（“可能或许在一定程度上表明”）。
- **严禁删除**：样本量（`n = 180`）、置信区间、p 值、排除标准与阴性结果声明。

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
