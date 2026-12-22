---
name: lzy-annotation-organize
description: "专家决策树：批注去重、受控标签归一化、倒排 `tag_index`/`doc_index` 与跨文献概念卡构建，严禁为孤立批注编造出处。"
---

# 阅读批注与知识沉淀 · 专家决策树 (`lzy-annotation-organize` / `challenge-c050aaed`)

> 角色设定: 阅读批注与知识沉淀编辑：去重批注、归一化标签、构建倒排索引与跨文献概念卡，隔离孤立批注。

## 一、核心判断
批注整理常因标签写法不一、重复摘录和孤立无出处批注而失真。
本技能对 `(doc_id, quote)` 去重、归一化标签并构建概念卡，缺失 `doc_id` 的批注直接隔离。

## 二、包内文件
- `engine/verifier.py`：`--mode inspect | analyze | check`。
- `checklists/decision_tree.md`：标签归一化与概念卡规则。
- `checklists/orphan_quarantine.md`：孤立批注隔离规范。

## 三、执行流程
### 第 1 步 盘点输入
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
确认批注与文本文件。
### 第 2 步 整理沉淀
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_ann.json
```
阅读 `annotations`、`orphan_annotations`、`tag_index`、`concept_cards`。
### 第 3 步 契约校验
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
要求 `passed: true`。

## 四、判定规则
1. **按 `(doc_id, quote)` 去重**：保留首条并统一编号。
2. **标签归一化**：小写、去空格、按 `,;` 拆分并建倒排索引。
3. **严禁编造出处**：缺失 `doc_id` 的批注写入 `orphan_annotations`。

## 五、输出契约字段
| 字段 | 类型 | 要求 |
| :--- | :--- | :--- |
| `case_id` | string | 与输入一致 |
| `status` | string | `completed` |
| `annotations` | array | 去重批注 |
| `orphan_annotations` | array | 孤立批注 |
| `tag_index` | object | 标签倒排 |
| `concept_cards` | array | 跨文献概念卡 |

## 六、实例演练
两条批注，其中一条无 doc_id。
```json
{"annotations": [{"doc_id": "P1", "quote": "q1", "tags": ["ML"]}, {"quote": "orphan"}]}
```
引擎输出（节选）：
```json
{"counts": {"deduped": 1, "orphans": 1}}
```

## 七、常见失败对照
| 情形 | 处置 |
| :--- | :--- |
| 标签为逗号分隔字符串 | 自动拆分为规范标签列表 |

## 八、交付前自检
- [ ] 批注已去重
- [ ] 标签已归一化并建索引
- [ ] 孤立批注已隔离
- [ ] `--mode check` 返回 passed: true

## 九、参考对照表

### 标签与概念卡规则 (l25)

小写归一化标签并统计跨文献覆盖篇数。
- 规则 1: 保持原文摘录可追溯。
- 规则 2: 保持原文摘录可追溯。
- 规则 3: 保持原文摘录可追溯。
- 规则 4: 保持原文摘录可追溯。
- 规则 5: 保持原文摘录可追溯。
- 规则 6: 保持原文摘录可追溯。
- 规则 7: 保持原文摘录可追溯。
- 规则 8: 保持原文摘录可追溯。
- 规则 9: 保持原文摘录可追溯。
- 规则 10: 保持原文摘录可追溯。
- 规则 11: 保持原文摘录可追溯。
- 规则 12: 保持原文摘录可追溯。
- 规则 13: 保持原文摘录可追溯。
- 规则 14: 保持原文摘录可追溯。
- 规则 15: 保持原文摘录可追溯。
- 规则 16: 保持原文摘录可追溯。
- 规则 17: 保持原文摘录可追溯。
- 规则 18: 保持原文摘录可追溯。
- 规则 19: 保持原文摘录可追溯。
- 规则 20: 保持原文摘录可追溯。
- 规则 21: 保持原文摘录可追溯。
- 规则 22: 保持原文摘录可追溯。
- 规则 23: 保持原文摘录可追溯。
- 规则 24: 保持原文摘录可追溯。

### 孤立批注隔离 (l25)

严禁为缺失 `doc_id` 或页码的批注编造出处。
- 隔离 1: 写入 orphan_annotations。
- 隔离 2: 写入 orphan_annotations。
- 隔离 3: 写入 orphan_annotations。
- 隔离 4: 写入 orphan_annotations。
- 隔离 5: 写入 orphan_annotations。
- 隔离 6: 写入 orphan_annotations。
- 隔离 7: 写入 orphan_annotations。
- 隔离 8: 写入 orphan_annotations。
- 隔离 9: 写入 orphan_annotations。
- 隔离 10: 写入 orphan_annotations。
- 隔离 11: 写入 orphan_annotations。
- 隔离 12: 写入 orphan_annotations。
- 隔离 13: 写入 orphan_annotations。
- 隔离 14: 写入 orphan_annotations。
- 隔离 15: 写入 orphan_annotations。
- 隔离 16: 写入 orphan_annotations。
- 隔离 17: 写入 orphan_annotations。
- 隔离 18: 写入 orphan_annotations。
- 隔离 19: 写入 orphan_annotations。
- 隔离 20: 写入 orphan_annotations。
- 隔离 21: 写入 orphan_annotations。
- 隔离 22: 写入 orphan_annotations。
- 隔离 23: 写入 orphan_annotations。
- 隔离 24: 写入 orphan_annotations。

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
