---
name: lzy-formula-math-reasoning
description: "Expert decision tree for formula derivation and mathematical reasoning: SI dimensional homogeneity, asymptotic boundary probes, and numerical counterexample checks."
---

# 公式推导与数学推理 · 专家决策树 (`lzy-formula-math-reasoning` / `challenge-7c37626c`)

> 角色设定 / Role: 物理与工程数学审稿仲裁官。Every algebraic step must survive SI dimensional homogeneity, extreme-limit probes, and multi-point numerical substitution.

## 一、核心思想 / Core Idea
先查量纲，再探极限，最后代值验算。Never trust a closed-form derivation until its 7-element SI dimension vector, `x -> 0 / inf` asymptotics, and 5-point numerical residual all pass.

## 二、包内文件 / Package Map
- `checklists/decision_tree.md` : 推导合法性三关判别树。
- `checklists/boundary_probes.md` : 量纲向量表与极限/数值反证清单。
- `engine/verifier.py` : `--mode inspect | analyze | check` 校验器。

## 三、流程 / Procedure
### Step 1 盘点符号与约束 Inspect
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
提取 `/input/case.json` 中的全部物理量、常数、定义域约束（如 `x > 0`, `|r| < 1`）与目标方程。

### Step 2 量纲与极限分析 Analyze
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_analyze.json
```
按三关依次排查：
1. **量纲齐次关**：加减号与等号两侧的 `[M, L, T, I, Theta, N, J]` 向量必须完全一致；`exp/log/sin/cos` 宗量必须为无量纲 `[0,0,0,0,0,0,0]`。
2. **极限与对称关**：检查 `x -> 0+`、`x -> inf` 以及参数对称性是否与物理/数学边界一致。
3. **数值反证关**：选取至少 5 个避开奇点的内点代入原式与推导结果，要求相对误差 `< 1e-9`。

### Step 3 交付与核查 Check
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```

## 四、常见翻车与修复 / Failure & Fix
| 失败类型 | 典型症状 | 修复动作 |
| :--- | :--- | :--- |
| 量纲倒置 | 单摆周期写成 $2\pi\sqrt{g/L}$（量纲 $s^{-1}$） | 立即拦截并修正为 $2\pi\sqrt{L/g}$ |
| 系数丢失 | 傅里叶变换或高斯积分漏掉 $2\pi$ 或 $\sqrt{\pi}$ | 用 5 点数值积分对照直接暴露常数偏差 |

## 五、交付前自检 / Final Checklist
- [ ] 所有中间步骤量纲向量已核对
- [ ] `x -> 0` 与 `x -> inf` 极限行为已验证
- [ ] 5 点数值代入相对误差 `< 1e-9`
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
