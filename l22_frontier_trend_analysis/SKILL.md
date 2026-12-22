---
name: lzy-frontier-trend-analysis
description: "Expert decision tree for multi-period bibliometric frontier trend analysis: CAGR, burst z-score, lifecycle taxonomy, and finite-corpus caveats."
---

# 前沿趋势分析 · 专家决策树 (`lzy-frontier-trend-analysis` / `challenge-073af7d3`)

> 角色设定 / Role: 科学计量与技术情报分析师。Compute exact year-by-year counts, CAGR, and burst z-scores strictly from `/input`, with explicit small-sample and cutoff caveats.

## 一、核心思想 / Core Idea
增长率要看基数，趋势判断不越界。Separate genuine accelerating frontiers from small-sample noise (`N_start < 3`) and partial-year truncation artifacts.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : 生命周期四分法与突发度判别树。
- `checklists/corpus_bounds.md` : 有限语料库小样本与截断年份护栏。
- `templates/output_template.json` : 交付物 JSON 骨架。
- `engine/verifier.py` : `--mode inspect | analyze | check` 校验器。

## 三、流程 / Procedure
### Step 1 盘点语料与年份分布 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
按 DOI/标题去重后统计逐年文献量，识别是否存在未完结年份（如仅覆盖 Q1-Q2 的截断年份）。

### Step 2 计算 CAGR、突发度与生命周期 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_analyze.json
```
1. **CAGR 计算**：`((C_end / C_start) ** (1 / span_years)) - 1`；当 `C_start < 3` 时强制附加 `low_base_warning`。
2. **突发度 (Burst Z-Score)**：`(C_recent - mu_prior) / max(sigma_prior, 1e-6)`。
3. **生命周期四分法**：
   - `emerging`（新兴萌芽）：早期基数低（`< 5`）且近期突发度 `z >= 1.5`。
   - `accelerating`（加速扩张）：`C_start >= 5`、`CAGR >= 20%` 且近两年连续正增长。
   - `plateauing`（平台稳定）：近三年 `|CAGR| < 10%`。
   - `declining`（回落衰退）：`CAGR <= -15%` 且近期同比下降。

### Step 3 交付与核查 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、计算示例 / Worked Example (2021-2025)
| 研究主题 | 2021 | 2022 | 2023 | 2024 | 2025 | CAGR | 生命周期判定 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 智能体工具调用 | 4 | 9 | 18 | 31 | 48 | +86.1% | `accelerating` |
| 静态规则文法 | 22 | 20 | 17 | 14 | 11 | -15.9% | `declining` |
| 神经符号混合推理 | 2 | 2 | 3 | 8 | 15 | +65.5% | `emerging` (`low_base_warning`) |

## 五、常见误区对照 / Common Pitfalls
| 误区 | 后果 | 正确做法 |
| :--- | :--- | :--- |
| 把 `1 -> 3` 写成暴涨 200% | 误导科研立项方向 | 同时披露原始篇数并标注 `low_base_warning` |
| 把未完结年份直接计入 CAGR | 末尾出现虚假断崖下跌 | 剔除截断年份后再算 CAGR，并在 `uncertainties` 说明 |

## 六、红线 / Red Lines
1. 严禁脱离 `/input` 语料库编造外部发文量或引用数。
2. 必须如实披露语料库覆盖的期刊/会议范围与时间截断边界。

## 七、交付前自检 / Final Checklist
- [ ] 逐年原始计数与 CAGR、Burst Z-Score 一一对应
- [ ] 小样本主题已附加 `low_base_warning`
- [ ] 截断年份与语料库边界已写入 `uncertainties`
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
