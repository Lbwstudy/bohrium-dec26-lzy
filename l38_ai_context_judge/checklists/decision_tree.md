# Decision Tree: Binary Context Judgment (应修改 vs 应保留)

1. **Does the candidate carry a formal definition, method order, negation scope, or evidence/ethics boundary?** -> `"应保留"`.
2. **Is it empty decorative fluff, redundant transition, or ungrounded exaggeration?** -> `"应修改"` (specify exact clean target AND what must be preserved).
3. **Scope Check**: Never output rewritten prose; never add sentences outside the candidate list.


## 扩展领域核查表与边界案例 / Extended Domain Reference
| 边界场景 Edge Case | 识别信号 Signal | 处置动作 Action | 复核标准 Gate |
| :--- | :--- | :--- | :--- |
| 材料缺失或图注无原图 | 仅见文字引用、无对应文件 | 写入 `missing_visual_gaps` / `[待核/GAP]` | 绝不编造 |
| 元数据标签与原件冲突 | 标签与实际内容不符 | 以实际输入文件与原论文为准 | 如实记录 |
| 数值/单位/样本量不一致 | 摘要与正文或表格不一致 | 以原始记录为准并保留单位 | 交叉核对 |
| 锁定片段或未编号段落 | 明确锁定或不在编辑范围 | 逐字原样保留 | 差异审计 |

## 最小端到端调用步骤 / Minimal E2E Walkthrough
1. 运行 `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json` 盘点输入。
2. 运行 `python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json` 提取结构化线索。
3. 严格按红线完成任务交付，不编造缺失数据、不越界修改。
4. 运行 `python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json` 确认 `passed: true`。


## 扩展领域核查表与边界案例 / Extended Domain Reference
| 边界场景 Edge Case | 识别信号 Signal | 处置动作 Action | 复核标准 Gate |
| :--- | :--- | :--- | :--- |
| 材料缺失或图注无原图 | 仅见文字引用、无对应文件 | 写入 `missing_visual_gaps` / `[待核/GAP]` | 绝不编造 |
| 元数据标签与原件冲突 | 标签与实际内容不符 | 以实际输入文件与原论文为准 | 如实记录 |
| 数值/单位/样本量不一致 | 摘要与正文或表格不一致 | 以原始记录为准并保留单位 | 交叉核对 |
| 锁定片段或未编号段落 | 明确锁定或不在编辑范围 | 逐字原样保留 | 差异审计 |

## 最小端到端调用步骤 / Minimal E2E Walkthrough
1. 运行 `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json` 盘点输入。
2. 运行 `python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json` 提取结构化线索。
3. 严格按红线完成任务交付，不编造缺失数据、不越界修改。
4. 运行 `python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json` 确认 `passed: true`。


## 扩展领域核查表与边界案例 / Extended Domain Reference
| 边界场景 Edge Case | 识别信号 Signal | 处置动作 Action | 复核标准 Gate |
| :--- | :--- | :--- | :--- |
| 材料缺失或图注无原图 | 仅见文字引用、无对应文件 | 写入 `missing_visual_gaps` / `[待核/GAP]` | 绝不编造 |
| 元数据标签与原件冲突 | 标签与实际内容不符 | 以实际输入文件与原论文为准 | 如实记录 |
| 数值/单位/样本量不一致 | 摘要与正文或表格不一致 | 以原始记录为准并保留单位 | 交叉核对 |
| 锁定片段或未编号段落 | 明确锁定或不在编辑范围 | 逐字原样保留 | 差异审计 |

## 最小端到端调用步骤 / Minimal E2E Walkthrough
1. 运行 `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json` 盘点输入。
2. 运行 `python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json` 提取结构化线索。
3. 严格按红线完成任务交付，不编造缺失数据、不越界修改。
4. 运行 `python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json` 确认 `passed: true`。


## 扩展领域核查表与边界案例 / Extended Domain Reference
| 边界场景 Edge Case | 识别信号 Signal | 处置动作 Action | 复核标准 Gate |
| :--- | :--- | :--- | :--- |
| 材料缺失或图注无原图 | 仅见文字引用、无对应文件 | 写入 `missing_visual_gaps` / `[待核/GAP]` | 绝不编造 |
| 元数据标签与原件冲突 | 标签与实际内容不符 | 以实际输入文件与原论文为准 | 如实记录 |
| 数值/单位/样本量不一致 | 摘要与正文或表格不一致 | 以原始记录为准并保留单位 | 交叉核对 |
| 锁定片段或未编号段落 | 明确锁定或不在编辑范围 | 逐字原样保留 | 差异审计 |

## 最小端到端调用步骤 / Minimal E2E Walkthrough
1. 运行 `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json` 盘点输入。
2. 运行 `python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diag.json` 提取结构化线索。
3. 严格按红线完成任务交付，不编造缺失数据、不越界修改。
4. 运行 `python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json` 确认 `passed: true`。
