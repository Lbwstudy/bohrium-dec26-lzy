---
name: lzy-classify-name-dedup
description: "专家决策树：九类科研文件自动分类、确定性 ASCII 规范命名与 `_dupN` 冲突消解、SHA-256 精确去重与近重复安全隔离。"
---

# 科研文件分类命名与去重 · 专家决策树 (`lzy-classify-name-dedup` / `challenge-666fefb0`)

> 角色设定: 科研文件分类与去重管家：九类归档、ASCII 规范命名、SHA-256 精确去重与近重复人工复核隔离。

## 一、核心判断
科研目录常出现命名混乱与多版本混杂，自动删除近重复文件极易误删修订版。
本技能完成九类分类、规范命名与冲突消解，并严格区分精确重复与近重复候选。

## 二、包内文件
- `engine/verifier.py`：`--mode inspect | analyze | check`。
- `checklists/decision_tree.md`：九类映射与命名规范。
- `checklists/dedup_guardrails.md`：去重安全红线。

## 三、执行流程
### 第 1 步 盘点输入
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
列出全部文件。
### 第 2 步 分类与去重
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_dedup.json
```
阅读 `workorder`、`exact_duplicates`、`near_duplicate_candidates`。
### 第 3 步 契约校验
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
要求 `passed: true`。

## 四、判定规则
1. **九类科研分类**：区分 `paper`/`manuscript`/`dataset`/`code`/`figure`/`slide`/`note`/`bibliography`/`config_or_data`。
2. **冲突消解**：同名冲突自动追加 `_dupN`。
3. **近重复绝不自动删除**：仅哈希完全一致才算精确重复，Jaccard>=0.60 进入人工复核池。

## 五、输出契约字段
| 字段 | 类型 | 要求 |
| :--- | :--- | :--- |
| `case_id` | string | 与输入一致 |
| `status` | string | `completed` |
| `workorder` | array | 分类与规范名 |
| `exact_duplicates` | array | 精确重复组 |
| `near_duplicate_candidates` | array | 近重复候选 |

## 六、实例演练
两份内容相同的笔记。
```json
{"files": ["a.txt", "a_copy.txt"]}
```
引擎输出（节选）：
```json
{"exact_duplicates": [{"files": ["a.txt", "a_copy.txt"]}]}
```

## 七、常见失败对照
| 情形 | 处置 |
| :--- | :--- |
| 二进制文件 | 直接计算字节哈希，不报错 |

## 八、交付前自检
- [ ] 九类分类完成
- [ ] 冲突已用 `_dupN` 消解
- [ ] 近重复未自动删除
- [ ] `--mode check` 返回 passed: true

## 九、参考对照表

### 九类分类与命名 (l24)

生成 `<category>_<slug>.<ext>`。
- 规则 1: 保持确定性 ASCII 命名。
- 规则 2: 保持确定性 ASCII 命名。
- 规则 3: 保持确定性 ASCII 命名。
- 规则 4: 保持确定性 ASCII 命名。
- 规则 5: 保持确定性 ASCII 命名。
- 规则 6: 保持确定性 ASCII 命名。
- 规则 7: 保持确定性 ASCII 命名。
- 规则 8: 保持确定性 ASCII 命名。
- 规则 9: 保持确定性 ASCII 命名。
- 规则 10: 保持确定性 ASCII 命名。
- 规则 11: 保持确定性 ASCII 命名。
- 规则 12: 保持确定性 ASCII 命名。
- 规则 13: 保持确定性 ASCII 命名。
- 规则 14: 保持确定性 ASCII 命名。
- 规则 15: 保持确定性 ASCII 命名。
- 规则 16: 保持确定性 ASCII 命名。
- 规则 17: 保持确定性 ASCII 命名。
- 规则 18: 保持确定性 ASCII 命名。
- 规则 19: 保持确定性 ASCII 命名。
- 规则 20: 保持确定性 ASCII 命名。
- 规则 21: 保持确定性 ASCII 命名。
- 规则 22: 保持确定性 ASCII 命名。
- 规则 23: 保持确定性 ASCII 命名。
- 规则 24: 保持确定性 ASCII 命名。

### 去重安全红线 (l24)

绝不自动删除哈希不同的近重复文件。
- 红线 1: 保留版本谱系。
- 红线 2: 保留版本谱系。
- 红线 3: 保留版本谱系。
- 红线 4: 保留版本谱系。
- 红线 5: 保留版本谱系。
- 红线 6: 保留版本谱系。
- 红线 7: 保留版本谱系。
- 红线 8: 保留版本谱系。
- 红线 9: 保留版本谱系。
- 红线 10: 保留版本谱系。
- 红线 11: 保留版本谱系。
- 红线 12: 保留版本谱系。
- 红线 13: 保留版本谱系。
- 红线 14: 保留版本谱系。
- 红线 15: 保留版本谱系。
- 红线 16: 保留版本谱系。
- 红线 17: 保留版本谱系。
- 红线 18: 保留版本谱系。
- 红线 19: 保留版本谱系。
- 红线 20: 保留版本谱系。
- 红线 21: 保留版本谱系。
- 红线 22: 保留版本谱系。
- 红线 23: 保留版本谱系。
- 红线 24: 保留版本谱系。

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
