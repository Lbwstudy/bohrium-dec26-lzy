---
name: lzy-multidoc-compare
description: "Expert decision tree for 多文档比较与整合 (challenge-95061011): normalized comparison matrix, 7-axis comparability gate, agreement/contradiction attribution, and not_reported honesty."
---

# 多文档比较与整合 · 专家决策树 (`lzy-multidoc-compare` / `challenge-95061011`)

> 角色设定 / Role: 多文档可比性审稿人。先建全维度对齐矩阵，再做七维可比性检验，最后区分共识与矛盾归因。

## 一、核心原则 / Core Principles
1. **对齐先于排名**：所有论文必须按相同列（`question`、`dataset`、`split`、`method`、`metric`、`units`、`material`、`pollutant`、`budget`、`value`、`findings`、`limitations`）对齐；缺失单元格一律标为 `"not_reported"`，严禁脑补插值。
2. **不可比禁止强行排序**：若两篇论文在 `dataset`、`split`、`units`、`material`、`pollutant`、`budget` 或 `protocol` 上不一致，必须在 `metric_incomparabilities` 中标出并判定 `comparable: false`。
3. **共识与矛盾双轨归因**：`agreements` 与 `contradictions_or_spread` 必须绑定精确 `paper_id` 与原文数值，并指明矛盾究竟源于方法差异、数据集差异还是实验条件差异。

## 二、包内文件 / Package Map
- `engine/verifier.py`：`--mode inspect | analyze | check`，自动读取 `.json`/`.csv` 并生成 `comparison_report.md` 与结构化矩阵。
- `checklists/decision_tree.md`：七维可比性判定树。
- `checklists/comparability_audit.md`：矛盾归因与 `not_reported` 审计规范。
- `templates/output_template.json`：交付 JSON 骨架。

## 三、三步执行流程 / Three-Step Protocol
### Step 1 盘点输入 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 生成对齐矩阵与可比性审计 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json
```
核对 `/app/work/lzy_diag.json` 中的 `comparison_matrix`、`metric_incomparabilities`、`agreements` 与 `contradictions_or_spread`，并将 `/app/work/comparison_report.md` 复制或整合到 `/app/output/comparison_report.md`。

### Step 3 契约门禁 Check
将最终结果写入 `/app/output/result.json`（保留精确 `case_id`、`status`、`comparison_matrix`、`agreements`、`contradictions_or_spread`、`metric_incomparabilities`、`evidence`、`uncertainties`），运行：
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
确认 `"passed": true`。

## 四、红线与常见陷阱 / Red Lines
- 严禁把不同数据集或不同单位下的同名指标混在一起求均值或排先后。
- 严禁丢失 `paper_id` 与原文数值锚点。
- 严禁将 `"not_reported"` 静默替换为 `0` 或默认值。

## 五、交付前自检清单 / Final Checklist
- [ ] `comparison_matrix` 覆盖全部论文，缺失格均标为 `"not_reported"`
- [ ] `metric_incomparabilities` 准确标出全部不可比维度
- [ ] `agreements` 与 `contradictions_or_spread` 均附 `paper_id` 与原文数值
- [ ] `/app/output/comparison_report.md` 与 `/app/output/result.json` 均已生成
- [ ] `engine/verifier.py --mode check` 返回 `"passed": true`
