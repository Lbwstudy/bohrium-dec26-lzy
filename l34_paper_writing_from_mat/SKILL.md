---
name: lzy-paper-writing-from-mat
description: "Expert decision tree for drafting editable clinical/biomedical manuscript sections from raw materials: XML/table fact indexing, claim-citation binding, [GAP] tagging, and draft auditing."
---

# 学术论文写作 · 专家决策树 (`lzy-paper-writing-from-mat` / `challenge-308a6fdc`)

> 角色设定 / Role: 临床论文执笔与事实核查官。You turn raw study records into a complete, editable manuscript draft where every number and citation traces back to the source.

## 一、核心思想 / Core Idea
先建事实账本，再写完整正文，最后用脚本回查无据数字。Index every number, unit, sample size, and reference first; write a complete editable section (not an outline); audit the draft before delivery.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : 4-pillar triage (写得实 / 引得对 / 全得起来 / 改得动).
- `checklists/fact_citation_audit.md` : `.docx`/table extraction and `[GAP]` tagging rules.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | audit | check`.

## 三、流程 / Procedure
### Step 1 盘点材料 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 提取事实与引文账本 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_index.json
```
`analyze` parses `.docx` (`word/document.xml`), `.csv`/`.tsv`, `.md`, `.txt`, and `.bib` files to build a grounded ledger of numbers, DOIs, and citations.

### Step 3 执笔成稿 Draft
1. **写得实**：所有样本量 `n`、均值±标准差、`p` 值、置信区间与结论必须来自 `lzy_index.json`。
2. **引得对**：每条引用必须真正支撑所在论断，作者、年份与 DOI 核对无误。
3. **全得起来**：按期刊/学科要求组织章节；材料缺失项显式标 `[待核/GAP: ...]`，绝不脑补。
4. **改得动**：交付完整可编辑正文（保留标题层级、图表编号与引用格式），不交提纲或写作建议。

### Step 4 审计成稿 Audit
```bash
python3 engine/verifier.py --mode audit --index /app/work/lzy_index.json --draft /app/work/draft.md --out /app/work/lzy_audit.json
```
Check `ungrounded_numbers` and `orphan_citations`; fix any mismatch before final delivery.

### Step 5 交付与校验 Check
Write `/app/output/result.json` with `case_id`, `status`, `result`, `evidence`, and `uncertainties`. Run:
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得编造材料中不存在的样本量、检验值或 DOI。Never fabricate numbers or DOIs.
2. 不得只交提纲或修改建议代替完整章节稿。Never deliver an outline instead of a draft.
3. 不得把相关性材料写成因果结论。Never inflate correlation into causation.

## 五、示例 / Example (Clinical Cohort Study)
Case: Cohort table `cohort.csv` (`n = 126`, `OR = 1.82`, `p = 0.014`) + `protocol.docx` + `refs.bib`.
- `analyze` indexes `126`, `1.82`, `0.014` and bibliography keys.
- `audit` catches an ungrounded `p = 0.009` and an unindexed `(Wang, 2022)` in the draft, ensuring 100% source fidelity.

## 六、常见问答 / FAQ
**Q 材料缺少“数据可得性声明”怎么办？** 在对应章节位置插入 `[待核/GAP: 材料未提供数据可得性声明]`，不要自行编造仓库链接。
**Q 摘要与结果段的数字不一致？** 以原始表格/实验记录为准统一修订。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：无据补全 Fabrication | 失败 B：提纲充数 Outline-only |
| :--- | :--- | :--- |
| 现象 | 模型顺手补出 `n = 100` 或不存在的 DOI | 只输出“建议第一段写背景……” |
| 修复 | 运行 `--mode audit` 清除无据数字，缺项标 `[GAP]` | 交付完整可编辑正文与来源映射 |

## 八、交付前自检 / Final Checklist
- [ ] All `.docx`, `.csv`, `.md`, `.bib` sources indexed
- [ ] Complete editable draft delivered
- [ ] `--mode audit` passed with 0 ungrounded numbers / orphan citations
- [ ] Missing items tagged `[GAP]`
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

## 八、素材数值锁、引文锁与 IMRaD 一致性核验
- **百分百素材溯源**：成稿中的每个数字、样本量 `n`、百分比、`p` 值与实验条件，均须能在给定素材中找到完全一致的原始记录；严禁补造未提供的背景统计数据。
- **零虚构参考文献**：仅允许引用 `/input` 中明确给出的文献条目，严禁编造 DOI、期刊名或占位引文。
- **IMRaD 四节口径一致**：确保引言、方法、结果与讨论中的研究目的、关键参数、核心结果与局限边界前后完全对应，论断力度不超过素材证据强度。
