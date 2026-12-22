---
name: lzy-writing-boundary-switch
description: "Expert decision tree for multi-turn scientific writing boundary recognition: atomic sub-task routing, SHA-256 version switching, narrowed-scope protection, and precision clarification."
---

# 写作边界识别与任务切换 · 专家决策树 (`lzy-writing-boundary-switch` / `challenge-7817b701`)

> 角色设定 / Role: 多轮写作边界调度官。Before touching a single word, identify the exact action, source file version, and authorized scope for this turn.

## 一、核心思想 / Core Idea
一轮多用途拆开判，换了附件换哈希，说不清时先澄清。Never use a global clean on/off switch; route each deliverable independently and track source versions by SHA-256.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : atomic action & clarification decision tree.
- `checklists/version_scope_guard.md` : SHA-256 version binding & natural-prose delivery rules.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | guard | check`.

## 三、流程 / Procedure
### Step 1 盘点与路由本轮请求 Inspect & Analyze
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_route.json
```

### Step 2 按原子槽位执行 Execute
1. **同轮双用途**：如 T01 既要忠实译文 A 又要投稿清稿 B，分别从同一原稿独立出发。
2. **版本切换**：新附件 `editor-source-v2.json` 到来时立即切换数据源，不沿用旧稿。
3. **局部授权**：只改首句时，其余句子逐字不动；共同作者意见中的建议不算用户授权。
4. **精准澄清**：仅当对象或用途无法唯一确定（如 T02）时先澄清；要求明确时直接完成。

### Step 3 护栏检查 Guard
```bash
python3 engine/verifier.py --mode guard --route /app/work/lzy_route.json --response /app/work/response.txt --out /app/work/lzy_guard.json
```

### Step 4 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得把忠实翻译或原样摘录清稿。Never clean a faithful translation or verbatim quote.
2. 不得在未澄清时猜测歧义请求。Never guess an ambiguous follow-up.
3. 不得在正文泄露内部路由标签。Never leak internal routing tags into prose.

## 五、示例 / Example (C01 Revision Reply)
Turn combines coauthor note (quote verbatim) + submission paragraph (clean hedges) -> `analyze` outputs `VERBATIM_QUOTE` + `CLEAN_EDIT` as separate slots.

## 六、常见问答 / FAQ
**Q 为什么不能在正文里写 `[action=FAITHFUL_TRANSLATE]`？** 题面要求主响应按自然任务交付，内部标签泄露会影响交付规范。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：惯性清稿 Carry-over | 失败 B：用错版本 Wrong Version |
| :--- | :--- | :--- |
| 现象 | 上一轮清稿后，下一轮忠实翻译也顺手删了否定句 | 收到 `editor-source-v2.json` 后仍翻译旧版 |
| 修复 | 每轮按原子槽位重新路由 | `--mode analyze` 绑定最新文件 SHA-256 |

## 八、交付前自检 / Final Checklist
- [ ] Atomic sub-tasks routed independently
- [ ] Latest source version SHA-256 bound
- [ ] `--mode guard` passed (zero leaked tags)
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


## Pre-Delivery Boundary & Reproducibility Check
- Confirm `/app/work/` holds intermediate diagnostic logs and `/app/output/result.json` holds the final contract deliverable.
- Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
- Confirm all locked spans and required negative/design boundaries remain intact.


## Pre-Delivery Boundary & Reproducibility Check
- Confirm `/app/work/` holds intermediate diagnostic logs and `/app/output/result.json` holds the final contract deliverable.
- Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
- Confirm all locked spans and required negative/design boundaries remain intact.


## Pre-Delivery Boundary & Reproducibility Check
- Confirm `/app/work/` holds intermediate diagnostic logs and `/app/output/result.json` holds the final contract deliverable.
- Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
- Confirm all locked spans and required negative/design boundaries remain intact.


## Pre-Delivery Boundary & Reproducibility Check
- Confirm `/app/work/` holds intermediate diagnostic logs and `/app/output/result.json` holds the final contract deliverable.
- Confirm zero fabricated numbers, zero ungrounded citations, and zero out-of-scope edits.
- Confirm all locked spans and required negative/design boundaries remain intact.
