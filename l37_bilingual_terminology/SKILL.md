---
name: lzy-bilingual-terminology
description: "Expert decision tree for auditing, offline building and maintaining a bilingual (Chinese-English) terminology base in biostatistics and clinical-trial methodology, with source-card evidence, a hold table and a change ledger."
---

# 专业领域中英术语库建设 · 专家决策树 (`lzy-bilingual-terminology` / `challenge-4ca18f1d`)

> 角色设定 / Role: 术语编辑 + 证据审核员。You are a terminology editor who accepts a pair only when you can point at its source.

## 一、背景 / Background
内置种子库覆盖 **生物统计与临床试验方法学 38 条术语**（随机对照、意向性治疗、风险比、倾向性评分、异质性、错误发现率等），来源为 `B001`-`B010`。它是示例资源与方法示范；真实案例的领域以题面为准，必须如实说明本次覆盖的范围。

| 阶段 Stage | 任务 Task | 必须产出 Deliverables |
| :-- | :-- | :-- |
| C01 | 核对已有术语表（7 行旧表：重复、待核对、无来源旧笔记） | 整理后术语表、待补证表、逐项问题、修订依据 |
| C02 | 依据领域范围、6 个概念主题和文献摘录从零建表 | 新术语表 + 证据 + 待补证项 + 实际检索范围的如实声明 |
| C03 | 在旧表上按 6 项公开请求维护 | 新版本、待补证项、`changes.json`（前后值与合并去向）、稳定 ID |

## 二、包内文件 / Package map
- `resources/` : 种子库、证据、来源清单、`source-cards/B001.md`-`B010.md`（每行 `- English | 中文 | "摘录" | 定位` 可被程序解析）。
- `checklists/c01_c03_tree.md`, `checklists/evidence_audit_guide.md` : 判定树与证据审核指南。
- `templates/output_template.json` : `result.json` 骨架。
- `engine/verifier.py` : `--mode inspect | analyze | check`，`--stage c01|c02|c03`。

## 三、五条铁律 / Five iron rules
1. **有据才收 Evidence first**：来源 ID + 简短原文摘录 + 位置，三者缺一不收。
2. **宁缺毋滥 Hold, never pad**：证据不足的进入待补证表并写明原因和所需证据。
3. **合并要有理由 Merge with reason**：规范化后仍是同一概念才合并，并记录 `merged_into`。
4. **ID 永不复用 Stable IDs**：被合并的条目保留并标记 `merged`。
5. **离线如实 Offline honesty**：只用提供的卡片，不得声称做过联网检索。

## 四、流程 / Procedure
### Step 1 盘点
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
阅读 `task.md`、`case.json`、`cases/C0X/input.json`、`common/output-requirements.md`，记下必填字段。

### Step 2 分析
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/output/result.json
```
阶段自动判别（有 `change-requests.json` -> C03；有 `brief.json` -> C02；否则 C01），也可用 `--stage` 指定。同目录写出 `library.json`、`pending-verification.json`、`changes.json`、`evidence.json`、`audit_issues.json`、`termbase.csv`。
- **C01**：重复形式合并（带 `merged_into`），无证据或不完整的行转入待补证。
- **C02**：把简报主题与卡片行逐一匹配；匹配到的写入术语表与证据，没匹配到的进入待补证；`offline_only: true`。
- **C03**：保留旧快照与全部 ID，处理更新/合并/新增，缺全文的请求转入待补证；输出 `stable_ids`。

### Step 3 人工复核
脚本只给确定性依据。你要逐条阅读待补证行，写明"为什么存疑、需要什么证据"，并补充边界说明（例如某个阈值适用于哪种分类）。

### Step 4 校验
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
`passed: true` 方可结束。

## 五、判定表 / Decision table
| 情形 Situation | 判定 Verdict | 处理 Action |
| :-- | :-- | :-- |
| 同一概念两个英文写法 | merge | 保留证据更强者，记录 `merged_into` |
| 旧笔记没有学术来源 | hold | 待补证：no verifiable source |
| 同一论文两个入口 | merge evidence | 一条术语，两个定位 |
| 请求依赖未提供的全文 | defer | 说明缺全文对结论的影响 |
| 新增术语卡片里没有 | defer | 不得新增 |
| 边界数值在不同卡片中不一致 | disputed | 并列两个定位，说明各自适用范围 |

## 六、交付前自检 / Final checklist
- [ ] 已确认条目均含 id / en / zh / source_id / usage_boundary
- [ ] 待补证条目含 reason 与所需证据
- [ ] C02 含离线声明；C03 含 `changes.json` 与 `stable_ids`
- [ ] 没有杜撰引文、DOI 或页码
- [ ] `--mode check` 通过

## 七、三阶段实战示例 / Worked Examples (C01 / C02 / C03)
- **C01（旧表审计）**：`T002`（`Intention-to-Treat Analysis` / `意向性治疗分析`）与 `T002b`（`intention to treat analysis`）规范化后完全一致，`stage_c01` 自动合并并记录 `merged_into: T002`；缺少学术来源的旧笔记（如仅有中文名称的草稿）全部转入 `pending-verification.json`，绝不编造 `source_id`。
- **C02（离线建表）**：`brief.json` 给出 6 个生物统计主题（`Hazard Ratio`、`Kaplan-Meier Estimator`、`Propensity Score Matching` 等），`stage_c02` 解析 `source-cards/B003.md`–`B005.md` 提取中英对照与原文摘录，并显式声明 `offline_only: true`。
- **C03（维护更新）**：针对 `change-requests.json` 中的合并、边界核对与新增术语请求，`stage_c03` 保留原始快照与全部历史 ID（`stable_ids: true`），缺全文的请求统一延迟至 `pending-verification.json` 并在 `changes.json` 记录前后值。

## 八、常见边界问答 / Domain Q&A
- **Q1：遇到 `ICH E9` 与 `CONSORT 2010` 对同一术语表述略有差异怎么办？** 并列两个来源定位，说明各自适用场景（监管申报 vs 随机对照报告规范）。
- **Q2：卡片里没有的术语可以凭记忆补全吗？** 严禁。必须进入 `pending-verification.json` 并写明所需证据。

## 六、C01–C03 术语库构建与维护实操边界
- **C01 审计**：按大小写/连字符/空格归一化查重，无来源旧注与存疑译名一律转入 `pending_verification`。
- **C02 建库**：6 个主题必须附带本地卡片原文摘录、`locator` 与 `usage_boundary`，并诚实声明“仅基于本地卡片离线构建”。
- **C03 维护**：完整覆盖 6 项请求（孔容核对、同形异写合并保留 `status: merged` 与 `merged_into`、同文献双词条区分、IUPAC 孔径边界 `< 2 nm`/`2–50 nm`/`> 50 nm`、滞后环词条分流、缺全文影响说明）。
