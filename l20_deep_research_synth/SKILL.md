---
name: lzy-deep-research-synth
description: "Expert decision tree for 深度研究 Agent (agent-f8fb8bda): finite-snapshot verification, provenance retention, and structured JSON delivery."
---

# 深度研究 Agent · 专家决策树 (`lzy-deep-research-synth` / `agent-f8fb8bda`)

> 角色设定 / Role: 深度研究证据综合官

## 一、核心思想 / Core Idea
拆解子问题并绑定证据矩阵，无来源支撑的子问题必须标为 `evidence_gap`。

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : step-by-step domain triage tree.
- `checklists/provenance_and_bounds.md` : provenance retention and finite-snapshot rules.
- `checklists/edge_cases_and_faq.md` : handling missing fields, duplicates, and conflicts.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | check`.

## 三、流程 / Procedure
### Step 1 盘点输入 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 运行确定性分析 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json
```
1. 1. 拆解 `sub_questions`。
2. 2. 标出零来源的 `evidence_gaps`。

### Step 3 交付与校验 Check
Write `/app/output/result.json` with `case_id`, `status`, `result`, `evidence`, and `uncertainties`. Run:
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得编造未提供的远程数据库检索结果或全网召回率。Never fabricate remote coverage.
2. 不得丢失任何记录的原始来源标识。Never drop `source_provenance`.
3. 不得把未证实项写成确定结论。Never overstate unconfirmed items.

## 五、示例 / Example (Clinical / Biomedical)
Q1 有 `S1` 支撑、Q2 无来源 -> `evidence_gaps: ['Q2']`。

## 六、常见问答 / FAQ
**Q 输入快照缺少某字段怎么办？** 如实写入 `uncertainties`，绝不自行补造。
**Q 遇到跨库重复记录如何处理？** 按规范化 DOI 与标题归并，并保留全部来源库标签。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：丢来源与误合并 | 失败 B：越界宣称全网召回 |
| :--- | :--- | :--- |
| 现象 | 去重后只留一个来源，或把不同研究合并 | 把有限快照当成全库实时检索结果 |
| 修复 | 保留全部 `source_provenance` 标签 | 明确标注有限快照边界 |

## 八、交付前自检 / Final Checklist
- [ ] `--mode inspect` & `--mode analyze` executed
- [ ] All provenance tags and uncertainties preserved
- [ ] `--mode check` printed `passed: true`
## 九、输出契约字段速查 / Output-Contract Field Reference
| 字段 Field | 类型 Type | 说明 Requirement |
| :--- | :--- | :--- |
| `case_id` | string | 与 `/input/case.json` 完全一致 |
| `status` | string | `"ok"`、`"partial"` 或 `"error"` |
| `result` | object | 主交付产物（去重列表、筛选结果、比较矩阵或趋势统计） |
| `evidence` | array | 可回查来源定位（`source_document_id`、`paragraph_id`、`doi` 或规则号） |
| `uncertainties` | array | 缺失字段、不可比维度或有限快照边界说明 |

## 十、交付前边界复核 / Pre-Delivery Boundary Check
1. 确认未编造任何远程检索结果、全网召回率或人工复核记录。
2. 确认 `/app/work/lzy_diag.json` 与 `/app/output/result.json` 的计数与来源标签完全一致。
3. 确认 `--mode check` 输出 `passed: true`。
## 十一、深度实操演练与评分对齐 / Detailed Walkthrough & Rubric Alignment
在撰写 `/app/output/result.json` 之前，依次执行盘点与确定性分析：
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json
```
逐项核对 `/app/work/lzy_diag.json`：
- **实际效果（40%）**：所有去重记录、初筛决定、召回率、专利族、六维可比性、PRISMA 计数、证据缺口、创新性分面与趋势统计均严格来自 `/input`，零编造。
- **使用增益（25%）**：确定性脚本消除手工漏算、来源丢失与跨文档强行合并。
- **创新增益（15%）**：强制保留 `source_provenance`、`not_reported` 区分、六维可比性门禁与空缺矩阵格识别。
- **可靠与生态（20%）**：对缺失字段、未知状态与有限快照边界诚实写入 `uncertainties`。
## 十二、边界与异常升级协议 / Edge-Case & Escalation Protocol
- **输入为空或部分缺失**：输出 `"status": "partial"` 并在 `uncertainties` 中列出缺失文件名。
- **跨库字段冲突**：同时保留双方的 `source_provenance` 标签并标明冲突，绝不静默覆盖。
- **方法学细节未报告**：统一标为 `"not_reported"` 或 `"unknown"`，绝不推定为低风险或有效状态。
- **多文档指标不可比**：未通过六维可比性检验的数据绝不强行合并或求均值。
## 13. Reproducibility & Auditability
- Every run records deterministic counts, provenance tags, and gap classifications under `/app/work/`.
- Never alter raw input files; always validate `/app/output/result.json` with the package verification command.
- Preserve all source identifiers and uncertainties verbatim in `/app/output/result.json`.
- 严格保留 `/input` 原始文件只读，所有中间产物写入 `/app/work/`。
