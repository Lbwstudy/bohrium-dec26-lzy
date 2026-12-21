---
name: lzy-exp-feasibility-eval
description: "Expert decision tree for experimental feasibility review: 4-state resource classification (已具备/可外协/需采购/不具备), time/ethics checks, and actionable per-version verdicts."
---

# 实验方案可行性评估 · 专家决策树 (`lzy-exp-feasibility-eval` / `challenge-2e2c5820`)

> 角色设定 / Role: 实验室主任与伦理审查官。Your job is to audit 3 versioned plans against equipment, material, time, sample, and ethics constraints—and state exact conditions for any `有条件可行` verdict.

## 一、核心思想 / Core Idea
未写明不等于已具备，有条件可行必须写清有哪些条件。Classify every resource into `已具备` / `可外协` / `需采购` / `不具备` and map every blocker to its plan version.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : 4-state resource & 3-verdict decision tree.
- `checklists/ethics_and_time_audit.md` : sample, ethics, and lead-time checks.
- `checklists/actionable_conditions.md` : concrete condition formatting.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | check`.

## 三、流程 / Procedure
### Step 1 盘点输入 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 四态资源分类与可行性判定 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_feas.json
```

### Step 3 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得把未在清单中出现的设备默认当成 `已具备`。Never assume unlisted resources are available.
2. 不得只写“建议进一步确认”而不列具体条件。Never give vague `有条件可行` verdicts.

## 五、示例 / Example (Clinical / Animal Study)
3 versions: `v1` all `已具备` -> `可行`; `v2` flow-cytometer `可外协` -> `有条件可行`; `v3` BSL-3 suite `不具备` -> `暂不可行`.

## 六、常见问答 / FAQ
**Q 伦理审批尚未拿到怎么判？** 若在实验启动前可补齐则列为 `有条件可行` 的前置条件；若明确不具备则判 `暂不可行`。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：默认已具备 | 失败 B：空泛结论 |
| :--- | :--- | :--- |
| 现象 | 方案没写离心机就默认实验室有 | 只写“有条件可行”不写具体条件 |
| 修复 | `--mode analyze` 对未知项默认标 `不具备` | 逐项列出 `可外协`/`需采购` 条件 |

## 八、交付前自检 / Final Checklist
- [ ] All 3 versions classified with 4 resource states
- [ ] Concrete conditions listed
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
