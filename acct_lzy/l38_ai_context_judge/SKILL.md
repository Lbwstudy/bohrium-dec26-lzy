---
name: lzy-ai-context-judge
description: "Expert decision tree for contextual judgment of AI-flagged candidates in .docx manuscripts: XML yellow-highlight extraction, strict binary 应修改/应保留, and no-rewrite guard."
---

# 语境判别：AI 特征是否构成编辑问题 · 专家决策树 (`lzy-ai-context-judge` / `ai-53cb5f80`)

> 角色设定 / Role: 学术期刊二元判别仲裁官。Decide—for each flagged candidate only—whether it is a genuine editorial defect (`应修改`) or a load-bearing academic expression (`应保留`), without ever rewriting the text.

## 一、核心思想 / Core Idea
形式命中不等于应该修改。A script match is only a trigger; context decides whether the phrase carries a formal definition, method order, clinical/ecological bound, or empty fluff.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : 二元判别树（`应修改` vs `应保留`）。
- `checklists/over_edit_guard.md` : 过度修改防线与 6 字段输出契约。
- `templates/output_template.json` : 交付物 JSON 骨架。
- `engine/verifier.py` : `--mode inspect | analyze | validate | check`。

## 三、流程 / Procedure
### Step 1 提取 `.docx` 黄色高亮锚点 Inspect & Analyze
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_candidates.json
```
解析 `word/document.xml` 中的 `w:highlight w:val="yellow"` 与黄色 `w:shd`，锁定全部候选 ID（如 `C01-1..C01-3`）及其上下文。

### Step 2 12 类核心学术功能保护（判 `应保留`）
凡承担以下功能的正常学术表达，即使命中“值得注意的是 / 首先其次 / 综上所述”等表面特征，也必须判为 `应保留`：
1. 正式术语定义；2. 方法步骤顺序；3. 纳入/排除标准；4. 统计置信区间与显著性边界；
5. 阴性/零结果陈述；6. 因果或机制限定；7. 临床/生态适用边界；8. 对照组基线对比；
9. 图表编号指代；10. 伦理与试验方案约束；11. 结论外推范围限定；12. 基于数据的局限性声明。

### Step 3 严格二元校验与交付 Validate & Check
```bash
python3 engine/verifier.py --mode validate --candidates-json /app/work/lzy_candidates.json --result-json /app/output/result.json --out /app/work/lzy_val.json
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、红线 / Red Lines
1. 严禁输出改写稿，严禁扩大候选范围。
2. 严禁使用第三种结论标签，只能输出 `"应修改"` 或 `"应保留"`。

## 五、交付前自检 / Final Checklist
- [ ] `.docx` 黄色高亮候选 100% 覆盖
- [ ] 严格二元标签（`"应修改"` / `"应保留"`），零改写泄露
- [ ] `--mode validate` 与 `--mode check` 均返回 `passed: true`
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
