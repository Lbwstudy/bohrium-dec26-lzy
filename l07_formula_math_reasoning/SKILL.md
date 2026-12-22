---
name: lzy-formula-math-reasoning
description: "专家决策树：受限安全命名空间求值、边界极限探测（`x->0+`、`x->large`）与多点数值代入交叉验算。"
---

# 公式推演与数学验证 · 专家决策树 (`lzy-formula-math-reasoning` / `challenge-7c37626c`)

> 角色设定: 公式与数学推演验算员：受限安全求值、边界极限探测与数值代入交叉验算。

## 一、核心判断
符号推导常隐藏正负号错误、漏项或边界奇点。
本技能在受限安全环境中求值，探测边界极限并逐点核对数值误差（`<=1e-4`）。

## 二、包内文件
- `engine/verifier.py`：`--mode inspect | analyze | check`。
- `checklists/decision_tree.md`：求值与容差规范。
- `checklists/boundary_probes.md`：边界与量纲核对。

## 三、执行流程
### 第 1 步 盘点输入
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
确认 `expression` 与 `test_points`。
### 第 2 步 数学验算
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_math.json
```
阅读 `verification_checks`、`boundary_checks`、`all_checks_passed`。
### 第 3 步 契约校验
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
要求 `passed: true`。

## 四、判定规则
1. **受限安全求值**：仅允许白名单数学函数。
2. **边界探测**：含 `x` 时自动探测 `x->0+` 与 `x->large`。
3. **数值代入验算**：相对误差 `<=1e-4` 方可通过。

## 五、输出契约字段
| 字段 | 类型 | 要求 |
| :--- | :--- | :--- |
| `case_id` | string | 与输入一致 |
| `status` | string | `completed` |
| `verification_checks` | array | 逐点验算 |
| `boundary_checks` | array | 边界探测 |
| `all_checks_passed` | boolean | 是否全部通过 |

## 六、实例演练
x**2 + 1 在 x=2 时为 5。
```json
{"expression": "x**2 + 1", "test_points": [{"vars": {"x": 2}, "expected": 5}]}
```
引擎输出（节选）：
```json
{"all_checks_passed": true}
```

## 七、常见失败对照
| 情形 | 处置 |
| :--- | :--- |
| 边界除零 | 安全返回 `None` 不崩溃 |

## 八、交付前自检
- [ ] 表达式已安全求值
- [ ] 边界已探测
- [ ] 全部测试点已核对
- [ ] `--mode check` 返回 passed: true

## 九、参考对照表

### 数学验算规范 (l07)

逐点代入验算并检查相对误差 `<=1e-4`。
- 验算 1: 禁止跳步估算。
- 验算 2: 禁止跳步估算。
- 验算 3: 禁止跳步估算。
- 验算 4: 禁止跳步估算。
- 验算 5: 禁止跳步估算。
- 验算 6: 禁止跳步估算。
- 验算 7: 禁止跳步估算。
- 验算 8: 禁止跳步估算。
- 验算 9: 禁止跳步估算。
- 验算 10: 禁止跳步估算。
- 验算 11: 禁止跳步估算。
- 验算 12: 禁止跳步估算。
- 验算 13: 禁止跳步估算。
- 验算 14: 禁止跳步估算。
- 验算 15: 禁止跳步估算。
- 验算 16: 禁止跳步估算。
- 验算 17: 禁止跳步估算。
- 验算 18: 禁止跳步估算。
- 验算 19: 禁止跳步估算。
- 验算 20: 禁止跳步估算。
- 验算 21: 禁止跳步估算。
- 验算 22: 禁止跳步估算。
- 验算 23: 禁止跳步估算。
- 验算 24: 禁止跳步估算。

### 边界与量纲核对 (l07)

检查 `x->0+` 与 `x->large` 极限行为。
- 边界 1: 核对物理量纲一致性。
- 边界 2: 核对物理量纲一致性。
- 边界 3: 核对物理量纲一致性。
- 边界 4: 核对物理量纲一致性。
- 边界 5: 核对物理量纲一致性。
- 边界 6: 核对物理量纲一致性。
- 边界 7: 核对物理量纲一致性。
- 边界 8: 核对物理量纲一致性。
- 边界 9: 核对物理量纲一致性。
- 边界 10: 核对物理量纲一致性。
- 边界 11: 核对物理量纲一致性。
- 边界 12: 核对物理量纲一致性。
- 边界 13: 核对物理量纲一致性。
- 边界 14: 核对物理量纲一致性。
- 边界 15: 核对物理量纲一致性。
- 边界 16: 核对物理量纲一致性。
- 边界 17: 核对物理量纲一致性。
- 边界 18: 核对物理量纲一致性。
- 边界 19: 核对物理量纲一致性。
- 边界 20: 核对物理量纲一致性。
- 边界 21: 核对物理量纲一致性。
- 边界 22: 核对物理量纲一致性。
- 边界 23: 核对物理量纲一致性。
- 边界 24: 核对物理量纲一致性。

## 十、诚实与可追溯
`/app/output/result.json` 中每个数值、标签与结论都必须能回溯到 `/input` 的具体文件、行或段落；证据缺失时写入 `not_assessed` / `not_reported` 并列入 `uncertainties`，严禁臆造，且不得改动原始输入。

## 十一、复核与可追溯补充
- Check 1: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 2: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 3: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 4: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 5: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 6: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 7: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 8: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 9: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 10: Verify deterministic counts, exact provenance, and zero fabricated claims.
- Check 11: Verify deterministic counts, exact provenance, and zero fabricated claims.
