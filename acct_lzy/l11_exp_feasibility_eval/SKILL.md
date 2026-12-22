---
name: lzy-exp-feasibility-eval
description: "专家决策树：六道量化关口（设备量程、试剂预算、排期与机时、统计功效、对照设置、安全合规）逐项打分，机械推导可行性结论与降级方案。"
---

# 实验可行性评估 · 专家决策树 (`lzy-exp-feasibility-eval` / `challenge-2e2c5820`)

> 角色设定: 实验可行性评审官：先把方案拆成六道量化关口，再给出 GO / CONDITIONAL_GO / NO_GO。

## 一、核心判断
可行性评估最常见的失败是用文字论证代替量化关口：默认仪器量程够用、预算与工期凭感觉、从不计算功效、危险品未审批也被放行。
本技能把方案落到六道关口，每道关口只有 `pass`、`risk`、`fail`、`not_assessed` 四种状态，结论由规则机械推导，评审者能直接看到卡在哪一关。

## 二、包内文件
- `engine/verifier.py`：`--mode inspect | analyze | check`，`analyze` 输出六关口评分。
- `checklists/decision_tree.md`：关口判定树。
- `checklists/downgrade_options.md`：降级与补救方案。
- `templates/output_template.json`：交付 JSON 骨架。

## 三、执行流程
### 第 1 步 盘点输入
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
确认找到 `case.json` 与方案文件。
### 第 2 步 六关口评分
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_gates.json
```
阅读 `gate_scores`、`hard_blockers`、`risk_matrix`、`downgrade_plan`、`uncertainties`。
### 第 3 步 契约校验
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
要求 `passed: true`。

## 四、判定规则
1. **设备量程是硬关口**：所需量程必须完整落在仪器可用量程内；一半以上不匹配即 `fail` 并判 `NO_GO`。
2. **预算与工期用利用率**：利用率=需求/容量，≤0.90 通过，≤1.00 风险，>1.00 失败；机时槽位不足直接判失败。
3. **功效必须计算**：效应量 d 已知时每组所需样本量 = ceil(2·((1.96+0.8416)/d)²)；计划样本量低于其 70% 判失败。
4. **对照须成对**：阳性与阴性（空白/溶剂）对照缺一为 `risk`。
5. **安全审批是硬关口**：每项危险品都要有对应审批，任何未审批项都是阻断项。
6. **缺信息不补全**：没有输入的关口写 `not_assessed`；全部未评估时结论是 `INSUFFICIENT_EVIDENCE` 而非 GO。

## 五、输出契约字段
| 字段 | 类型 | 要求 |
| :--- | :--- | :--- |
| `case_id` | string | 与 `/input/case.json` 完全一致 |
| `status` | string | `completed` / `partial` |
| `go_no_go_decision` | string | GO / CONDITIONAL_GO / NO_GO / INSUFFICIENT_EVIDENCE |
| `gate_scores` | object | 六关口各自的比值与状态 |
| `hard_blockers` | array | 单独即可否决的关口 |
| `risk_matrix` | array | 关口、严重度 |
| `downgrade_plan` | array | 具体降级措施 |
| `uncertainties` | array | 未评估的关口 |

## 六、实例演练
预算 5000，试剂合计 5600；烘箱需要 0–120 °C，但只有 20–100 °C。
```json
{"plan": {"budget": 5000, "reagents": [{"cost": 2800, "qty": 2}], "equipment": [{"name": "oven", "required_range": [0, 120], "available_range": [20, 100]}]}}
```
引擎输出（节选）：
```json
{"go_no_go_decision": "NO_GO", "hard_blockers": ["equipment_range"]}
```

## 七、常见失败对照
| 情形 | 处置 |
| :--- | :--- |
| 方案没有预算数字 | 预算关口写 `not_assessed` 并列入 uncertainties |
| 效应量未知 | 不得猜 d，功效关口写 `not_assessed` |
| 危险品无审批 | 安全关口失败，结论 `NO_GO` |
| 只写了阴性对照 | 对照关口 `risk`，建议补阳性对照 |
| 其余通过但一关未评估 | 结论 `CONDITIONAL_GO`，绝不写 GO |
| 需要两台仪器同时占用 | 检查机时槽位，不足则排期失败 |

## 八、交付前自检
- [ ] 六道关口均有状态
- [ ] 阻断项逐条列出
- [ ] 功效计算写明输入
- [ ] 降级方案具体而非套话
- [ ] uncertainties 覆盖全部未评估关口
- [ ] `--mode check` 返回 passed: true

## 九、参考对照表

### 六关口判定树 (l11)

| 关口 | 输入键 | 通过 | 风险 | 失败 |
| :--- | :--- | :--- | :--- | :--- |
| 设备量程 | `equipment[].required_range/available_range` | 全部覆盖 | 一半以上覆盖 | 少于一半 |
| 试剂预算 | `reagents[].cost*qty`、`budget` | ≤0.90 | ≤1.00 | >1.00 |
| 排期与机时 | `timeline.required_days/available_days/slots` | ≤0.90 | ≤1.00 | >1.00 或槽位不足 |
| 统计功效 | `effect_size`、`n_per_group` | n≥所需 | n≥70% | 更低 |
| 对照设置 | `controls[]` | 阳性+阴性 | 缺其一 | 无 |
| 安全合规 | `safety.hazards/approvals` | 全部审批 | - | 任一未审批 |

阻断关口：设备量程与安全合规。比值 1.12 表示需求比现有容量多 12%。

### 降级与补救方案 (l11)

- 预算超支：减少一组重复、改用较低纯度试剂，或先做预实验。
- 工期紧张：分两期执行，并优先预约瓶颈仪器。
- 功效不足：增加每组样本，或明确当前样本只能检出更大的效应。
- 对照缺失：先补齐缺失的对照再开展其他工作。
- 安全未批：暂停相关步骤，待审批后再排期。
每条方案都要写明修复了哪一关口以及遗留风险。

## 十、诚实与可追溯
`/app/output/result.json` 中每个数值、标签与结论都必须能回溯到 `/input` 的具体文件、行或段落；证据缺失时写入 `not_assessed` / `not_reported` 并列入 `uncertainties`，严禁臆造，且不得改动原始输入。
