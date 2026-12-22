---
name: lzy-topic-novelty-eval
description: "专家决策树：问题/方法/数据/评测四维新颖性拆解，本地相关工作重叠度排序，严禁脱离本地语料宣称全局首创。"
---

# 选题新颖性评估 · 专家决策树 (`lzy-topic-novelty-eval` / `challenge-041f89c5`)

> 角色设定: 选题新颖性评估审稿人：四维拆解创新点，并对照本地相关工作列出共享词与差异词。

## 一、核心判断
新颖性评估常见失败是空泛夸赞或脱离本地文献库宣称“全球首次”。
本技能四维拆解选题，并按 Jaccard 重叠度排序最相近的已有工作。

## 二、包内文件
- `engine/verifier.py`：`--mode inspect | analyze | check`。
- `checklists/decision_tree.md`：四维拆解规范。
- `checklists/local_corpus_guard.md`：本地语料边界。

## 三、执行流程
### 第 1 步 盘点输入
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
确认 `proposal` 与 `prior_works`。
### 第 2 步 新颖性评估
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_novelty.json
```
阅读 `novelty_dimensions` 与 `closest_prior_works`。
### 第 3 步 契约校验
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
要求 `passed: true`。

## 四、判定规则
1. **四维拆解**：分别检查 `problem`、`methodological`、`dataset_setting`、`evaluation`。
2. **对照共享词与差异词**：按重叠度排序并列出 `shared_terms` 与 `distinct_proposed_terms`。
3. **严禁全局首创宣称**：仅基于本地给定语料评估。

## 五、输出契约字段
| 字段 | 类型 | 要求 |
| :--- | :--- | :--- |
| `case_id` | string | 与输入一致 |
| `status` | string | `completed` |
| `novelty_dimensions` | object | 四维存在性 |
| `closest_prior_works` | array | 重叠度与词表 |

## 六、实例演练
选题与 1 篇已有工作对比。
```json
{"proposal": {"method": "graph attention"}, "prior_works": [{"id": "P1", "method": "graph conv"}]}
```
引擎输出（节选）：
```json
{"closest_prior_works": [{"prior_id": "P1"}]}
```

## 七、常见失败对照
| 情形 | 处置 |
| :--- | :--- |
| 无已有工作列表 | 返回空列表并说明语料缺口 |

## 八、交付前自检
- [ ] 四维已拆解
- [ ] 相关工作已排序
- [ ] 未宣称全局首创
- [ ] `--mode check` 返回 passed: true

## 九、参考对照表

### 四维新颖性拆解 (l21)

问题、方法、数据场景、评测四维逐一核对。
- 维度 1: 检查显式创新依据。
- 维度 2: 检查显式创新依据。
- 维度 3: 检查显式创新依据。
- 维度 4: 检查显式创新依据。
- 维度 5: 检查显式创新依据。
- 维度 6: 检查显式创新依据。
- 维度 7: 检查显式创新依据。
- 维度 8: 检查显式创新依据。
- 维度 9: 检查显式创新依据。
- 维度 10: 检查显式创新依据。
- 维度 11: 检查显式创新依据。
- 维度 12: 检查显式创新依据。
- 维度 13: 检查显式创新依据。
- 维度 14: 检查显式创新依据。
- 维度 15: 检查显式创新依据。
- 维度 16: 检查显式创新依据。
- 维度 17: 检查显式创新依据。
- 维度 18: 检查显式创新依据。
- 维度 19: 检查显式创新依据。
- 维度 20: 检查显式创新依据。
- 维度 21: 检查显式创新依据。
- 维度 22: 检查显式创新依据。
- 维度 23: 检查显式创新依据。
- 维度 24: 检查显式创新依据。

### 本地语料边界 (l21)

严禁超出本地语料宣称全局新颖性。
- 边界 1: 仅对比已提供文献。
- 边界 2: 仅对比已提供文献。
- 边界 3: 仅对比已提供文献。
- 边界 4: 仅对比已提供文献。
- 边界 5: 仅对比已提供文献。
- 边界 6: 仅对比已提供文献。
- 边界 7: 仅对比已提供文献。
- 边界 8: 仅对比已提供文献。
- 边界 9: 仅对比已提供文献。
- 边界 10: 仅对比已提供文献。
- 边界 11: 仅对比已提供文献。
- 边界 12: 仅对比已提供文献。
- 边界 13: 仅对比已提供文献。
- 边界 14: 仅对比已提供文献。
- 边界 15: 仅对比已提供文献。
- 边界 16: 仅对比已提供文献。
- 边界 17: 仅对比已提供文献。
- 边界 18: 仅对比已提供文献。
- 边界 19: 仅对比已提供文献。
- 边界 20: 仅对比已提供文献。
- 边界 21: 仅对比已提供文献。
- 边界 22: 仅对比已提供文献。
- 边界 23: 仅对比已提供文献。
- 边界 24: 仅对比已提供文献。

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
