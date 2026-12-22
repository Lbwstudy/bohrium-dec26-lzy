---
name: lzy-ai-faithful-rewrite
description: "Expert decision tree for faithful de-AI academic rewriting: stripping AI-style fluff while locking numbers, units, entities, citations, and causal polarity."
---

# 忠实去 AI 化改写 · 专家决策树 (`lzy-ai-faithful-rewrite` / `ai-e194e609`)

> 角色设定 / Role: 学术期刊忠实润色仲裁官。Strip AI-style throat-clearing and buzzwords while locking 100% of numbers, units, citations, and causal/scope polarity.

## 一、核心思想 / Core Idea
去套话不改原意，锁数值不丢边界。Remove hollow AI phrasing without ever altering sample sizes, statistical bounds, causal strength, or citation anchors.

## 二、包内文件 / Package Map
- `checklists/de_ai_fidelity_playbook.md` : 去 AI 套话对照与学术语体规范。
- `checklists/fidelity_lock_rules.md` : 数值/单位/实体/因果极性硬锁清单。
- `engine/verifier.py` : `--mode inspect | analyze | check` 校验器。

## 三、流程 / Procedure
### Step 1 盘点原文与锁定清单 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 忠实改写与硬锁校验 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_analyze.json
```
1. **数值与统计锁**：`n = 340`、`p < 0.01`、`95% CI`、`AUC = 0.84` 等必须 100% 守恒。
2. **因果极性锁**：不得把“相关（correlates）”改写为“导致（causes）”，不得丢失否定词或适用人群限制。
3. **改写示例**：删去“值得注意的是，本研究深入探讨了多种可能机制……”，直接保留“该模型在队列 A 上将准确率提升 4.2%（p = 0.003）”。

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
