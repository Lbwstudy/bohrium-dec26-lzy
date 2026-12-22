---
name: lzy-lit-screen-rank
description: "专家决策树：显式 PICO 纳入排除标准、公开权重打分、边界复核池与 PRISMA 风格排除原因统计。"
---

# 文献筛选与排序 · 专家决策树 (`lzy-lit-screen-rank` / `challenge-2dd1f64c`)

> 角色设定: 文献筛选排序审稿人：先用显式纳排标准逐篇判定，再用公开权重打分，保留边界池与 PRISMA 排除统计。

## 一、核心判断
筛选结果只有在每个决定都可审计时才可信。不透明的排序、缺失的排除理由、没有边界文献清单，都会让短名单失去说服力。
本技能逐篇对照显式标准判定，记录全部排除原因，用公开权重给纳入文献打分，并按原因类别汇总排除数量。

## 二、包内文件
- `engine/verifier.py`：`--mode inspect | analyze | check`。
- `checklists/decision_tree.md`：纳排标准判定树。
- `checklists/scoring_and_prisma.md`：打分公式与 PRISMA 统计。
- `templates/output_template.json`：交付 JSON 骨架。

## 三、执行流程
### 第 1 步 盘点输入
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
确认候选文献与标准都在 `case.json`。
### 第 2 步 筛选排序
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_screen.json
```
阅读 `ranked_shortlist`、`excluded`、`borderline_review_pool`、`prisma_exclusion_tally`。
### 第 3 步 契约校验
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
要求 `passed: true`。

## 四、判定规则
1. **标准全部显式**：`include`、`exclude`、`allowed_designs`、`year_min`、`pico` 均来自输入，不得自行添加。
2. **每个排除都有理由**：一篇可同时有多个理由，全部记录。
3. **公开权重**：相关性 0.40（PICO 覆盖）、严谨度 0.30（研究设计）、样本量 0.15（log10 n）、时效 0.15。
4. **边界池**：仅因一条理由被排除、且 PICO 覆盖率不低于 0.5 的文献交给人工复核。
5. **PRISMA 统计**：按理由类别计数，保证筛选数=纳入数+排除数。
6. **缺字段不补全**：字段缺失就降低得分或记理由，绝不替作者填值。

## 五、输出契约字段
| 字段 | 类型 | 要求 |
| :--- | :--- | :--- |
| `case_id` | string | 与输入一致 |
| `status` | string | `completed` |
| `ranked_shortlist` | array | id、得分、PICO 覆盖 |
| `excluded` | array | id 与排除理由 |
| `borderline_review_pool` | array | 单理由排除 |
| `prisma_exclusion_tally` | object | 理由→数量 |
| `counts` | object | 筛选、纳入、排除数量 |

## 六、实例演练
两篇候选，其中一篇为 2008 年论文。
```json
{"criteria": {"year_min": 2015, "include": ["stroke"]}, "candidates": [{"id": "A", "title": "Stroke RCT", "year": 2020, "design": "rct", "n": 400}, {"id": "B", "title": "Stroke study", "year": 2008}]}
```
引擎输出（节选）：
```json
{"counts": {"screened": 2, "included": 1, "excluded": 1}}
```

## 七、常见失败对照
| 情形 | 处置 |
| :--- | :--- |
| 没有给出标准 | 不按规则纳入任何文献，仅按得分排序并说明 |
| 研究设计缺失 | 严谨度取中性值 0.4 |
| id 重复 | 保留第一条并报告 |
| 缺摘要 | 仅按标题匹配并降低置信度 |
| 全部被排除 | 返回空短名单与统计 |
| 中文标题 | 按子串匹配 |

## 八、交付前自检
- [ ] 已回显使用的标准
- [ ] 每个排除都有理由
- [ ] 权重已公开
- [ ] 边界池已给出
- [ ] PRISMA 统计已给出
- [ ] `--mode check` 返回 passed: true

## 九、参考对照表

### 纳排标准判定树 (l14)

1. 年份低于 `year_min` → 排除（`year<N`）。
2. 命中任一 `exclude` 词 → 排除。
3. 研究设计不在 `allowed_designs` → 排除。
4. 缺少任一 `include` 词 → 排除。
5. 统计 PICO 各要素是否在标题/摘要中出现，得到覆盖率。
没有任何排除理由才纳入。

## 匹配说明
关键词在标题、摘要与研究设计字段中按不区分大小写的子串匹配。同义词如果任一即可接受，请在标准中写成正则或分别说明；否则所有 include 词都必须出现。每篇被排除文献都列出缺失词，方便调整标准。
对于仅因单条次要条件被排除但 PICO 覆盖率达标的高潜文献，务必放入边界复核池。

### 打分与 PRISMA 统计 (l14)

得分 = 0.40×相关性 + 0.30×严谨度 + 0.15×样本量 + 0.15×时效。
严谨度：RCT 1.0、队列 0.7、病例对照 0.6、横断面 0.45、综述 0.3、病例报告 0.2、未知 0.4。
样本量 = min(1, log10(n+1)/3.5)；时效 = clamp((年份−2010)/16)。
PRISMA：按 `year`、`excluded_term`、`design_not_allowed`、`missing_include_term` 分类计数。

## 复核留痕
输出中保留原始标准对象，便于他人复现筛选。得分相同时样本量大者优先，仍相同则年份新者优先。
同时记录每篇被排除文献的缺失要素与边界复核建议，确保二次审稿时无需重读全文即可快速复核与溯源定位。

## 十、诚实与可追溯
`/app/output/result.json` 中每个数值、标签与结论都必须能回溯到 `/input` 的具体文件、行或段落；证据缺失时写入 `not_assessed` / `not_reported` 并列入 `uncertainties`，严禁臆造，且不得改动原始输入。
