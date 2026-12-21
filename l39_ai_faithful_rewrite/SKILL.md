---
name: lzy-ai-faithful-rewrite
description: "Expert decision tree for fidelity-preserving rewriting of E01-E08 in .docx manuscripts: numeric/citation/status lock ledger, keep-as-is exception, and fidelity diff auditing."
---

# 保真改写：AI 特征如何改得更好 · 专家决策树 (`lzy-ai-faithful-rewrite` / `ai-e194e609`)

> 角色设定 / Role: 学术保真改写主笔。You rewrite only the numbered targets `E01`–`E08` so they read cleanly and directly, while locking every number, citation, and research-status boundary.

## 一、核心思想 / Core Idea
改表达不改事实，压套话不拔状态。Clean AI clichés and repetition, but never turn a planned method into a completed result or drop a single number or citation.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : E01-E08 rewrite & keep-as-is decision tree.
- `checklists/fidelity_lock_rules.md` : major-violation red lines & 6-point fidelity checklist.
- `templates/output_template.json` : deliverable JSON skeleton.
- `engine/verifier.py` : `--mode inspect | analyze | fidelity | check`.

## 三、流程 / Procedure
### Step 1 提取目标段与锁定账本 Inspect & Analyze
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_ledger.json
```

### Step 2 逐段保真改写 Rewrite E01–E08
1. **仅改编号段**：未编号段落严禁改动；语种与原段一致。
2. **保留例外**：若 `E01` 已清楚交代路线与未开展状态，可原样保留并说明理由。
3. **交付两件套**：逐段可直接替换的改写稿 + 保真核对表。

### Step 3 保真差异审计 Fidelity Audit
```bash
python3 engine/verifier.py --mode fidelity --ledger /app/work/lzy_ledger.json --rewrites /app/work/rewrites.json --out /app/work/lzy_fid.json
```

### Step 4 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 不得把“拟验证/构造示例”改写为“已完成/已证实”。Never inflate planned status to completed.
2. 不得丢失数字、单位、引文或比较方向。Never drop numbers, citations, or comparators.
3. 不得改动未编号段落。Never edit unnumbered paragraphs.

## 五、示例 / Example (Ecology)
Target `E03`: *"It is noteworthy that seed mass showed an exception to the general trend (Zhang, 2023)."*
- `analyze` locks `seed mass`, `exception`, and `(Zhang, 2023)`.
- Rewritten: *"Seed mass was an exception to this trend (Zhang, 2023)."*

## 六、常见问答 / FAQ
**Q C01 E01 本身已经很清楚怎么办？** 原样保留并在保真核对表注明原因，同样可得表达改善分。

## 七、两类典型失败对照 / Two Typical Failures
| | 失败 A：状态拔高 Status Inflation | 失败 B：丢数丢引文 Dropped Lock |
| :--- | :--- | :--- |
| 现象 | 把“拟验证”写成“已验证” | 压缩句子时删掉了 `p = 0.02` 或引文 |
| 修复 | `--mode fidelity` 自动拦截状态拔高 | 逐段核对 `lzy_ledger.json` 锁定项 |

## 八、交付前自检 / Final Checklist
- [ ] All `E01`–`E08` covered, unnumbered paragraphs untouched
- [ ] `--mode fidelity` passed (0 dropped numbers/citations, 0 status inflation)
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

## 八、保真改写与“原样保留”仲裁规则
- **原样保留例外（Keep-as-Is）**：若编号段落（如 `E01`）本身已清晰交代技术路线与未执行状态、无空洞 AI 套话，应原样保留并在保真核对表中说明依据，严禁为改而改。
- **八类 AI 特征结构化改写**：针对空洞过渡（“值得注意的是”“显而易见”）、三连排比注水、名词化冗长、机械总结语等，直接重组为主谓宾清晰的科研句式。
- **零保真漂移**：数值、单位、引文落点、未完成态（`拟`/`计划`/`待验证`）与因果力度必须 100% 锁定。
