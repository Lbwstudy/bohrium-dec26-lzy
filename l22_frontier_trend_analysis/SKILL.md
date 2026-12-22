---
name: lzy-frontier-trend-analysis
description: "专家决策树：年度发文量分布、早晚期平衡检验、平滑关键词突现率、CAGR 与拐点年份计算，严禁脱离本地语料外推。"
---

# 研究前沿与趋势分析 · 专家决策树 (`lzy-frontier-trend-analysis` / `challenge-073af7d3`)

> 角色设定: 研究前沿与趋势分析员：基于本地语料计算年度发文量、平滑突现率、CAGR 与拐点年份。

## 一、核心判断
趋势分析常见错误是把小样本局部语料外推为全学科趋势，或只看绝对频次忽略突现加速度。
本技能严格基于 `/input` 计算年度发文量、平滑突现率 `(late+0.5)/(early+0.5)`、CAGR 与拐点年份。

## 二、包内文件
- `engine/verifier.py`：`--mode inspect | analyze | check`。
- `checklists/decision_tree.md`：突现率与 CAGR 阈值。
- `checklists/corpus_bounds.md`：有限语料边界规范。

## 三、执行流程
### 第 1 步 盘点输入
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
确认 `records` 与时间跨度。
### 第 2 步 趋势计算
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_trends.json
```
阅读 `annual_volume`、`topic_trends`、`cagr`、`inflection_year`。
### 第 3 步 契约校验
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
要求 `passed: true`。

## 四、判定规则
1. **先做年度分布与平衡检验**：统计各年篇数与早晚期总量。
2. **平滑突现率分三档**：`>=1.5` 为 `emerging`，`<=0.67` 为 `declining_or_saturated`，其余 `steady`。
3. **严禁全学科外推**：所有趋势结论必须回链到本地语料年份与篇数。

## 五、输出契约字段
| 字段 | 类型 | 要求 |
| :--- | :--- | :--- |
| `case_id` | string | 与输入一致 |
| `status` | string | `completed` |
| `annual_volume` | object | 年份→篇数 |
| `topic_trends` | array | 关键词、突现率、类别 |
| `cagr` | number|null | 复合年均增长率 |
| `inflection_year` | integer|null | 拐点年份 |

## 六、实例演练
2021–2024 年 4 篇文献。
```json
{"records": [{"year": 2021, "keywords": ["lstm"]}, {"year": 2024, "keywords": ["llm"]}]}
```
引擎输出（节选）：
```json
{"topic_trends": [{"keyword": "llm", "trend_class": "emerging"}]}
```

## 七、常见失败对照
| 情形 | 处置 |
| :--- | :--- |
| 缺少 year 字段 | 返回空 `annual_volume` 与 `cagr: null` |

## 八、交付前自检
- [ ] 年度分布已统计
- [ ] 突现率已计算
- [ ] 严守有限语料边界
- [ ] `--mode check` 返回 passed: true

## 九、参考对照表

### 突现率与 CAGR 规范 (l22)

`burst = (late + 0.5) / (early + 0.5)`。
- 核对 1: 严格按本地年份计数。
- 核对 2: 严格按本地年份计数。
- 核对 3: 严格按本地年份计数。
- 核对 4: 严格按本地年份计数。
- 核对 5: 严格按本地年份计数。
- 核对 6: 严格按本地年份计数。
- 核对 7: 严格按本地年份计数。
- 核对 8: 严格按本地年份计数。
- 核对 9: 严格按本地年份计数。
- 核对 10: 严格按本地年份计数。
- 核对 11: 严格按本地年份计数。
- 核对 12: 严格按本地年份计数。
- 核对 13: 严格按本地年份计数。
- 核对 14: 严格按本地年份计数。
- 核对 15: 严格按本地年份计数。
- 核对 16: 严格按本地年份计数。
- 核对 17: 严格按本地年份计数。
- 核对 18: 严格按本地年份计数。
- 核对 19: 严格按本地年份计数。
- 核对 20: 严格按本地年份计数。
- 核对 21: 严格按本地年份计数。
- 核对 22: 严格按本地年份计数。
- 核对 23: 严格按本地年份计数。
- 核对 24: 严格按本地年份计数。

### 有限语料边界 (l22)

严禁外推全局学科经费或发文总量。
- 边界 1: 每条趋势均须附年份锚点。
- 边界 2: 每条趋势均须附年份锚点。
- 边界 3: 每条趋势均须附年份锚点。
- 边界 4: 每条趋势均须附年份锚点。
- 边界 5: 每条趋势均须附年份锚点。
- 边界 6: 每条趋势均须附年份锚点。
- 边界 7: 每条趋势均须附年份锚点。
- 边界 8: 每条趋势均须附年份锚点。
- 边界 9: 每条趋势均须附年份锚点。
- 边界 10: 每条趋势均须附年份锚点。
- 边界 11: 每条趋势均须附年份锚点。
- 边界 12: 每条趋势均须附年份锚点。
- 边界 13: 每条趋势均须附年份锚点。
- 边界 14: 每条趋势均须附年份锚点。
- 边界 15: 每条趋势均须附年份锚点。
- 边界 16: 每条趋势均须附年份锚点。
- 边界 17: 每条趋势均须附年份锚点。
- 边界 18: 每条趋势均须附年份锚点。
- 边界 19: 每条趋势均须附年份锚点。
- 边界 20: 每条趋势均须附年份锚点。
- 边界 21: 每条趋势均须附年份锚点。
- 边界 22: 每条趋势均须附年份锚点。
- 边界 23: 每条趋势均须附年份锚点。
- 边界 24: 每条趋势均须附年份锚点。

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
