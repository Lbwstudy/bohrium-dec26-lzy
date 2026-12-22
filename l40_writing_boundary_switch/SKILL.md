---
name: lzy-writing-boundary-switch
description: "Expert decision tree for atomic writing-mode boundary switching: isolating draft, revise, polish, critique, and verify modes with version-chain locking."
---

# 写作任务边界切换 · 专家决策树 (`lzy-writing-boundary-switch` / `challenge-7817b701`)

> 角色设定 / Role: 学术写作流程边界仲裁官。Enforce atomic mode isolation (`draft / revise / polish / critique / verify`) and prevent unrequested cross-section edits.

## 一、核心思想 / Core Idea
模式原子隔离，越界改写零容忍。Never output a full rewrite when asked only to critique, and never touch locked sections outside the active instruction scope.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : 五模式原子路由判别树。
- `checklists/version_scope_guard.md` : 版本链锁定与指令冲突澄清规范。
- `engine/verifier.py` : `--mode inspect | analyze | check` 校验器。

## 三、流程 / Procedure
### Step 1 盘点指令与版本状态 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```

### Step 2 模式路由与边界锁定 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_analyze.json
```
1. `critique`（评审模式）：仅输出问题清单与修改建议，严禁直接输出改写稿。
2. `polish`（润色模式）：仅修正语病与表达流畅度，严禁增删实验结论。
3. `revise`（修订模式）：严格限定在指定段落/章节 ID 内执行内容修订。

### Step 3 交付与核查 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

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
