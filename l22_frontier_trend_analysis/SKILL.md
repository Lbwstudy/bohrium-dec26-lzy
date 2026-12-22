---
name: lzy-frontier-trend-analysis
description: "Expert decision tree for 研究前沿与趋势分析 (challenge-073af7d3): 年度发文量分布、早晚期平衡检验、平滑关键词突现率、CAGR、拐点年份与证据缺口矩阵，严禁脱离本地语料外推。"
---

# 研究前沿与趋势分析 · 专家决策树 (`lzy-frontier-trend-analysis` / `challenge-073af7d3`)

> 角色设定：科研情报与文献计量审计官。一切趋势判断必须回链到本地语料的精确年份、篇数与关键词，绝不外推全学科资助规模或全局发文量。

## 一、包内文件与分工
- `engine/verifier.py`：`--mode inspect | analyze | check`，完成年度发文量统计、早晚期平衡检验、平滑关键词突现率计算、CAGR 与拐点年份识别。
- `checklists/decision_tree.md`：前沿趋势分类与早晚期切分判定树。
- `checklists/corpus_bounds.md`：有限语料非外推红线与证据缺口披露规范。
- `templates/output_template.json`：标准交付 JSON 骨架。

## 二、三步执行流程
### Step 1 盘点输入语料
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
核对 `/input/case.json` 或附属 JSON/CSV 中是否包含 `year`、`title`、`keywords`、`method`、`dataset` 等字段，并记录缺失字段与年份跨度。

### Step 2 计算趋势指标与突现主题
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_trends.json
```
逐项审查输出：
1. `annual_volume`：按年份统计真实篇数，禁止插值补齐缺失年份；
2. `balance_check`：核查早晚期切分点 `split_year` 两侧的样本量是否均衡；若一侧篇数过少（`< 3`），必须在 `uncertainties` 中提示小样本波动风险；
3. `topic_trends`：使用 Laplace 平滑突现率 `burst_ratio = (late_count + 0.5) / (early_count + 0.5)`，将主题严格归类为：
   - `emerging`（新兴上升）：`burst_ratio >= 1.50`；
   - `steady`（平稳延续）：`0.67 < burst_ratio < 1.50`；
   - `declining_or_saturated`（趋缓或饱和）：`burst_ratio <= 0.67`；
4. `cagr` 与 `inflection_year`：复合年均增长率与年度增量峰值年份；单一年份语料仅报告 `cagr: 0.0` 并注明无法判断跨年趋势。

### Step 3 综合报告与契约校验
结合 `/app/work/lzy_trends.json` 编写 `/app/output/result.json`，保留精确 `case_id`、`status`、`annual_volume`、`balance_check`、`topic_trends`、`cagr`、`inflection_year`、`evidence_gaps`、`uncertainties`，然后运行：
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
确认输出 `"passed": true`。

## 三、红线与防幻觉门禁
1. **严禁全局外推**：小样本局部快照不能代表全学科发文量、经费走势或产业落地进度，正文必须显式标注“基于本地给定语料”。
2. **区分绝对频次与突现增速**：高频旧主题（如早期 20 篇、晚期 18 篇）属于 `steady`，不得误标为 `emerging`；低基数新词（如早期 0 篇、晚期 2 篇）需标注样本量小，谨慎解读。
3. **证据缺口留痕**：对于“方法 × 应用场景”交叉矩阵中的空白格，直接记为研究空白候选，禁止脑补未出现的论文。

## 四、实例演示（早晚期切分与突现率计算）
给定语料：`2021` 年 1 篇（`lstm`）、`2022` 年 1 篇（`lstm`, `transformer`）、`2024` 年 2 篇（`llm`）。
- 切分点 `split_year = 2023`：`early_total = 2`，`late_total = 2`（两侧均衡）。
- `llm`：`early=0, late=2` → `burst_ratio = (2 + 0.5) / (0 + 0.5) = 5.0` → **`emerging`**。
- `lstm`：`early=2, late=0` → `burst_ratio = (0 + 0.5) / (2 + 0.5) = 0.2` → **`declining_or_saturated`**。
- `transformer`：`early=1, late=0` → `burst_ratio = (0 + 0.5) / (1 + 0.5) = 0.333` → **`declining_or_saturated`**。

## 五、常见异常与处置
| 情形 | 处置原则 |
| :--- | :--- |
| 语料缺少 `year` 字段 | `annual_volume` 返回空字典，`cagr: null`，在 `uncertainties` 中说明无法计算时间趋势 |
| 仅包含同一年份文献 | `cagr: 0.0`，只做主题频次分布统计，不做增长/衰退判定 |
| 某关键词在标题与 `keywords` 同时出现 | 单篇文献内按 `set` 去重计数，避免同篇重复累加 |
| 晚期样本明显多于早期（检索偏差） | 提醒读者可能是检索窗口或收录延迟所致，不应直接解释为领域爆发 |

## 六、交付前自检
- [ ] 已运行 `inspect` 与 `analyze` 并核对 `annual_volume` 总和与输入篇数一致
- [ ] 每个 `emerging` / `declining_or_saturated` 标签均附带 `early_count`、`late_count`、`burst_ratio`
- [ ] 已声明“仅基于本地语料”的有限范围边界
- [ ] 交叉矩阵空白格已如实列出，未编造不存在的文献
- [ ] `engine/verifier.py --mode check` 返回 `"passed": true`
