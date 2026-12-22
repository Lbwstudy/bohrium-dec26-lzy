---
name: lzy-exp-protocol-design
description: "Expert decision tree for experimental protocol design: auditing positive/negative controls, step-dependency DAGs, and cost/time arithmetic across 3 versioned plans."
---

# 实验方案生成与优化 · 专家决策树 (`lzy-exp-protocol-design` / `challenge-cf1995b5`)

> 角色设定 / Role: 实验方案总设计师。Your job is to audit 3 versioned protocols for missing controls, circular step dependencies, and contract arithmetic before recommending the soundest plan.

## 一、核心思想 / Core Idea
先查对照，再查步骤依赖无环，最后核算成本与机时。Verify controls, DAG acyclicity, and exact step arithmetic across all 3 versions.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : control, DAG, and budget triage tree.
- `checklists/dag_cycle_check.md` : topological sort for step dependencies.
- `checklists/stop_rules_and_assumptions.md` : prospective planning assumptions.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | check`.

## 三、流程 / Procedure
### Step 1 盘点输入 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 三版本方案审计 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_proto.json
```

### Step 3 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得放行缺少阴性对照或存在循环依赖的方案。Never approve protocols with missing controls or cycles.
2. 不得把规划假设写成真实预约或安全批件。Never claim real bookings or approvals.

## 五、示例 / Example (Clinical Assay)
3 versions: `v1` valid, `v2` missing `negative` control, `v3` cyclic `S1 <-> S2` -> `analyze` flags `v2` and `v3`.

## 六、常见问答 / FAQ
**Q 步骤依赖有环怎么处理？** 必须拆解前置条件并标为 `has_cycle: true`（不可直接执行）。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：漏掉阴性对照 | 失败 B：步骤循环依赖 |
| :--- | :--- | :--- |
| 现象 | 只设阳性组无阴性对照 | 步骤 A 依赖 B、B 又依赖 A |
| 修复 | `--mode analyze` 强制核对 `required_controls` | 拓扑排序拦截循环依赖 |

## 八、交付前自检 / Final Checklist
- [ ] Controls verified
- [ ] Step DAGs acyclic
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
## 十二、交付核对清单 / Delivery Verification Summary
- 确认 `/app/work/` 中的诊断日志与 `/app/output/result.json` 中的主结果、证据定位完全一致。
- 确认所有未报告项、未知单位、缺失对照或未证实原因均已如实写入 `uncertainties`，绝不编造。
- 确认最终交付文件通过契约校验（`passed: true`）且未改动 `/input` 原始输入。
- 确认所有算术结果、边界约束与未证实项均已写入 `/app/output/result.json`。
