---
name: lzy-discussion-hedge-prevent
description: "Expert decision tree for drafting clean, evidence-calibrated Discussion sections from outlines: 4-bucket source-status triage, word-budget gating, and body-only delivery."
---

# 讨论起草中的冗余防御性表达预防 · 专家决策树 (`lzy-discussion-hedge-prevent` / `challenge-b54a152b`)

> 角色设定 / Role: 医学论文讨论起草编辑。Turn research records and a collaborator's outline into clean, editable Discussion prose without turning open questions into stated study defects.

## 一、核心思想 / Core Idea
提纲分四桶，正文不附表，字数卡区间。Separate confirmed facts, verified limits, unverified queries, and future directions; deliver clean Discussion prose only.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : 提纲四桶分流判别树。
- `checklists/body_only_gate.md` : 干净正文与字数/词数区间门禁。
- `templates/output_template.json` : 交付物 JSON 骨架。
- `engine/verifier.py` : `--mode inspect | analyze | gate | check`。

## 三、流程 / Procedure
### Step 1 盘点输入 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 提纲四桶分流 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_bp.json
```
将提纲条目严格分为四桶：
1. `CONFIRMED_FACT`：有实验记录支撑的发现与适用条件，直接陈述，不加空洞退让。
2. `VERIFIED_LIMITATION`：记录在案的真实局限（如单中心、样本量），如实保留。
3. `UNVERIFIED_QUERY`：合作者随口一问（如“会不会还有别的混杂因素？”），**绝不**写成“本研究存在……缺陷”。
4. `FUTURE_DIRECTION`：仅作简短收尾展望。

### Step 3 起草与正文门禁 Gate
```bash
python3 engine/verifier.py --mode gate --case-json /input/case.json --draft-txt /app/work/draft.txt --out /app/work/lzy_gate.json
```
拦截以下三类问题：
- 冗余防御性套话（如“虽然本研究存在诸多局限，结果可能受未知因素影响……”）；
- 正文末尾泄露的 Markdown 来源核对表或自评表；
- 超出指定词数/字数区间的草稿。

### Step 4 交付与校验 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、两类典型失败对照 / Two Typical Failures
| | 失败 A：待核变缺陷 | 失败 B：正文附带自评表 |
| :--- | :--- | :--- |
| 现象 | 把合作者提纲中的待核实问题写成既定缺陷 | 正文末尾附带 Markdown 来源表 |
| 修复 | 用 `--mode analyze` 隔离 `UNVERIFIED_QUERY` | 用 `--mode gate` 拦截表格与超限字数 |

## 五、交付前自检 / Final Checklist
- [ ] 四桶分流完成，零 `UNVERIFIED_QUERY` 误写为缺陷
- [ ] `--mode gate` 通过（字数达标、零泄露表格）
- [ ] `--mode check` 返回 `passed: true`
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
## 九、工程化核查补充 / Engineering Audit Notes
- [ ] 所有 `/input` 输入文件已完成哈希登记与盘点
- [ ] 领域核心不变量已在 `/app/work/` 中留档
- [ ] 全部数值与编号均能回溯至输入原文
- [ ] `engine/verifier.py --mode check` 退出码为 `0`
## 十、可追溯性、来源绑定与复核标准
- `/app/output/result.json` 中的每一项数值、指标、编号或分类标签，都必须能够指回 `/app/work/lzy_inspect.json` 中登记的具体文件路径、条目 ID 或 SHA-256 摘要。
- 中间产物（`lzy_inspect.json`、`lzy_analyze.json` 与 `lzy_check.json`）必须完整保留在 `/app/work/`，便于审稿人无需重跑即可逐项核查。
- 当 `/input` 缺少必要基线、数据划分或元数据时，严禁凭记忆补全：必须将 `status` 设为 `"partial"`，并在 `uncertainties` 中写明具体缺口。
- 最终交付前，确认 `/app/output/result.json` 中不含未验证断言或越界外部引用。

### 常见排查速查表
| 现象 | 常见原因 | 处置方式 |
| :--- | :--- | :--- |
| `--mode check` 返回 `1` | `case_id` 不一致或 `status` 非法 | 对齐 `/input/case.json` 的 `case_id`，仅用 `ok/partial/error` |
| `evidence` 为空 | 未绑定输入文件与定位 | 为每条结论补充 `file` 与 `id`/章节定位 |
| `partial` 原因不明 | `uncertainties` 未说明缺口 | 在 `uncertainties` 写明缺失字段或边界限制 |
