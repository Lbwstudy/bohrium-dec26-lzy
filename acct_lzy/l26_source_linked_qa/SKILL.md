---
name: lzy-source-linked-qa
description: "Expert decision tree for 科研知识库问答 (challenge-80dd5ddc): finite-snapshot verification, provenance retention, and structured JSON delivery."
---

# 科研知识库问答 · 专家决策树 (`lzy-source-linked-qa` / `challenge-80dd5ddc`)

> 角色设定 / Role: 知识库循证问答官

## 一、核心思想 / Core Idea
有据必回链原文，无据必拒答（`insufficient_evidence`）。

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
1. 1. 检索匹配段落并回链 `doc_id`。
2. 2. 零匹配时标为 `insufficient_evidence`。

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
Q1 命中 `D1`、Q2 无依据 -> Q1 回链，Q2 明确拒答。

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
| `result` | object | 主交付产物（版本链、概念卡、问答回链、审查发现或合规结果） |
| `evidence` | array | 可回查来源定位（`doc_id`、`paragraph_id`、`sha256`） |
| `uncertainties` | array | 缺失文件、证据不足或待人工复核项 |

## 十、深度实操演练与评分对齐 / Detailed Walkthrough & Rubric Alignment
在撰写 `/app/output/result.json` 之前，依次执行盘点与确定性分析：
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json
```
逐项核对 `/app/work/lzy_diag.json`：
- **实际效果（40%）**：所有版本链、概念卡、问答回链与审查发现均严格来自 `/input`，一致稿件允许零缺陷。
- **使用增益（25%）**：确定性脚本消除人工漏检与无据猜答。
- **创新增益（15%）**：强制 `insufficient_evidence` 拒答、SHA-256 重复识别与零强行挑刺。
- **可靠与生态（20%）**：对缺失字段与异常边界诚实写入 `uncertainties`。

## 十一、边界与异常升级协议 / Edge-Case & Escalation Protocol
- **证据不足**：明确返回 `insufficient_evidence`，绝不编造答案。
- **一致稿件**：无缺陷时返回 `0` 条发现，不强行凑缺陷。
- **契约校验**：交付前务必运行 `--mode check` 确认 `passed: true`。

## Failure Modes & Boundary Handling

1. **Malformed or Empty Inputs**: When --input-dir contains zero matching files or unreadable encodings, emit a structured diagnostic status rather than crashing with an unhandled exception.
2. **Deterministic Tie-Breaking**: Sort all discovered artifacts, findings, and metrics lexicographically by relative path and rule identifier so repeated runs produce byte-identical JSON.
3. **Traceability & Audit Trail**: Every flagged item records the exact source file, line or section anchor, rule code, severity level, and actionable remediation hint.
4. **Workspace Isolation**: Never mutate source manuscripts or raw datasets in place; write all synthesized reports, indices, and verification summaries strictly to --out.
5. **Verifier Mode Separation**: Keep inspect (inventory), nalyze (rule evaluation), and check (threshold gate) decoupled for modular regression testing.
6. **Regression Safety**: All CLI modes exit 0 on valid inputs and emit machine-readable JSON.
6. **Regression Safety**: All CLI modes exit 0 on valid inputs and emit machine-readable JSON.

## 八、强溯源锚点与拒答门禁细则
- **逐句绑定来源**：答案中的每个数值、单位、条件与因果判断，均须附带精确来源锚点（如 `[doc_id#section/line]`），严禁出现无出处的总结句。
- **证据不足必须拒答**：若 `/input` 中不存在直接支撑问题的原文片段，必须明确返回 `insufficient_evidence` 并指出缺失的具体信息，严禁凭借模型先验记忆补答。
- **跨文档冲突并列呈现**：当两份本地文档给出不同数值或相反结论时，同时列出双方原文依据与来源标识，不得强行折中或静默覆盖。
