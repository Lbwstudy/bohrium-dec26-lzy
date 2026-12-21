---
name: lzy-ai-context-judge
description: "Expert decision tree for contextual judgment of AI-flagged candidates in .docx manuscripts: XML yellow-highlight extraction, strict binary 应修改/应保留, and no-rewrite guard."
---

# 语境判别：AI 特征是否构成编辑问题 · 专家决策树 (`lzy-ai-context-judge` / `ai-53cb5f80`)

> 角色设定 / Role: 学术期刊二元判别仲裁官。Your job is to decide—for each flagged candidate only—whether it is a genuine editorial defect (`应修改`) or a load-bearing academic expression (`应保留`), without ever rewriting the text.

## 一、核心思想 / Core Idea
形式命中不等于应该修改。A script match is only a trigger; context decides whether the phrase carries a definition, method order, clinical/ecological bound, or empty fluff.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : binary triage tree (`应修改` vs `应保留`).
- `checklists/over_edit_guard.md` : severe over-edit prevention & 6-field output contract.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | validate | check`.

## 三、流程 / Procedure
### Step 1 盘点与提取高亮锚点 Inspect & Analyze
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_cands.json
```
`analyze` parses `word/document.xml` for yellow highlights (`w:highlight w:val="yellow"` / yellow `w:shd`) and candidate IDs (`C01-1`, etc.).

### Step 2 逐项语境判别 Judge
For each candidate ID ONLY:
1. **读语境**：C01 看本句与相邻句；C02 结合结果、讨论与局限；C03 回看命题、伦理边界与方法顺序。
2. **严格二元**：仅输出 `"应修改"` 或 `"应保留"`。
3. **写清六要素**：`candidate_id`, `observed_features`, `verdict`, `contextual_function`, `traceable_evidence`, `handling_direction`。

### Step 3 校验二元与范围 Validate
```bash
python3 engine/verifier.py --mode validate --candidates /app/work/lzy_cands.json --judgments /app/work/judgments.json --out /app/work/lzy_val.json
```

### Step 4 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得输出改写稿，不得扩大候选范围。Never rewrite the manuscript or add non-candidate sentences.
2. 不得把正式定义、方法步骤、否定范围或证据边界判为 `应修改` 去削弱。Never over-edit load-bearing bounds.
3. 不得使用第三种结论标签。Only `"应修改"` or `"应保留"`.

## 五、示例 / Example (Clinical Review)
Candidate `C01-2`: *"However, this association was not observed in patients aged >= 65 years."*
- Function: clinical applicability boundary & negation scope.
- Verdict: `"应保留"`, `handling_direction`: preserve age-stratified boundary verbatim.

## 六、常见问答 / FAQ
**Q 候选句里出现了“值得注意的是”，一定判应修改吗？** 不一定；若后接关键实验限制或反例，应判 `应保留` 或仅提示局部精简连接词。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：机械误杀 Over-edit | 失败 B：越界改写 Scope Leak |
| :--- | :--- | :--- |
| 现象 | 把临床适用边界判为 `应修改` 并建议删除 | 在输出里顺手给出了整段改写稿 |
| 修复 | 先识别语境功能再下二元结论 | 用 `--mode validate` 拦截改写稿与越界 ID |

## 八、交付前自检 / Final Checklist
- [ ] All `.docx` yellow-highlighted candidates covered
- [ ] Strictly `"应修改"` or `"应保留"`
- [ ] Zero rewritten text, zero extra IDs
- [ ] `--mode validate` & `--mode check` passed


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

## 八、二元判别边界与学术功能保护细则
- **严格二选一**：每项候选仅输出 `应修改` 或 `应保留`，附带观察到的表达特征、语境功能、可回查依据与处理方向；绝不改写原文，绝不擅自扩大候选范围。
- **保护清单**：承担正式定义、方法步骤顺序、证据范围限定、对照实验结果对比的正常学术表达，即使命中形式特征也必须判为 `应保留`。
