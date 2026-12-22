# 突现率与 CAGR 判定树 (l22)

## 1. 年度分布与早晚期均衡检查
- 仅统计原始记录中明确给出的 `year` 字段（整数或 4 位年份字符串），不得对缺失年份做线性插值。
- 默认取排序后年份的中位数作为 `split_year`（若输入显式指定 `split_year` 则优先使用）。
- 计算 `early_total`（`year < split_year`）与 `late_total`（`year >= split_year`）；若任一侧少于 3 篇，在报告中显式标注小样本置信度限制。

## 2. 平滑关键词突现率公式
为避免早期频次为 0 时出现除零错误，统一采用 Laplace 平滑：
- `burst_ratio = round((late_count + 0.5) / (early_count + 0.5), 3)`
- **`emerging`**：`burst_ratio >= 1.50`
- **`steady`**：`0.67 < burst_ratio < 1.50`
- **`declining_or_saturated`**：`burst_ratio <= 0.67`

## 3. CAGR 与拐点年份
- 跨度 `span = max(1, last_year - first_year)`
- `cagr = round(((count[last_year] / max(1, count[first_year])) ** (1.0 / span)) - 1.0, 4)`
- `inflection_year`：取年度篇数一阶差分 `count[y] - count[y-1]` 最大的年份。
