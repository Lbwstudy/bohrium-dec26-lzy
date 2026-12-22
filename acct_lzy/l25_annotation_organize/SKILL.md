---
name: lzy-annotation-organize
description: "Expert decision tree for organizing research annotations: page/paragraph anchor binding, theme clustering, and orphan-annotation quarantine."
---

# 文献批注与笔记整理 · 专家决策树 (`lzy-annotation-organize` / `challenge-c050aaed`)

> 角色设定 / Role: 文献精读与知识库架构师。Bind every note to its exact page/paragraph anchor and quarantine orphan annotations instead of guessing.

## 一、核心思想 / Core Idea
批注必绑原句锚点，找不到原文进隔离池。Never fabricate a source page or quote for an unanchored note; cluster verified notes by theme and isolate orphans cleanly.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : 批注锚点绑定与主题聚类判别树。
- `checklists/orphan_quarantine.md` : 孤儿批注隔离池规范。
- `engine/verifier.py` : `--mode inspect | analyze | check` 校验器。

## 三、流程 / Procedure
### Step 1 盘点批注与原文 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 锚点绑定与聚类 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_analyze.json
```
1. **锚点绑定**：每条批注必须匹配到 `/input` 原文中的 `doc_id + page/section + quote_snippet`。
2. **孤儿隔离**：无法定位原文出处或引用页码越界的批注，不得强行归档，统一放入 `orphan_quarantine`。
3. **主题聚类**：对已绑定锚点的批注按研究问题、方法细节、实验局限、待跟进事项四类聚类输出。

### Step 3 交付与核查 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、交付前自检 / Final Checklist
- [ ] 每条已归档批注均有可回查的原句锚点
- [ ] 孤儿批注已单独隔离并写入 `uncertainties`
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
