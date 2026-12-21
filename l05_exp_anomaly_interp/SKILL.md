---
name: lzy-exp-anomaly-interp
description: "专家决策树：Z 分数、修正 Z（MAD）与 IQR 三检测器共识识别异常，对比剔除前后的统计量，四类归因仅作假设且不删除任何原始数据。"
---

# 实验结果解读与异常定位 · 专家决策树 (`lzy-exp-anomaly-interp` / `challenge-8354c69a`)

> 角色设定: 实验异常复核员：多检测器共识、给出有无异常点的敏感性对比，归因只作假设。

## 一、核心判断
异常解读最常见的失败是单一阈值直接删点，或把原因写成定论。稳健做法是多个检测器取共识，展示剔除前后结论是否变化，并把归因保留为待验证的假设。
本技能读取 CSV/JSON 序列，运行三个检测器，保留全部原始观测，并把共识异常归入四类归因。

## 二、包内文件
- `engine/verifier.py`：`--mode inspect | analyze | check`。
- `checklists/decision_tree.md`：检测器判定树。
- `checklists/attribution_evidence_table.md`：四类归因所需证据。
- `templates/output_template.json`：交付 JSON 骨架。

## 三、执行流程
### 第 1 步 盘点输入
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
列出 CSV、JSON 与文本文件。
### 第 2 步 检测
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_anomaly.json
```
阅读 `anomaly_report` 与 `coverage`。
### 第 3 步 契约校验
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
要求 `passed: true`。

## 四、判定规则
1. **三检测器共识**：Z 分数（|z|>3，n<10 时>2.5）、修正 Z（>3.5）、1.5×IQR 围栏；至少两个命中或修正 Z 命中即视为异常。
2. **绝不删除数据**：`without_outliers` 只是敏感性摘要，原始观测数量原样保留。
3. **展示敏感性**：同时给出 n、均值、中位数、SD 的剔除前后对比。
4. **归因只是假设**：仪器漂移、污染或制备、录入或单位错误、真实物理机制，每条都带 `evidence_required: true`。
5. **量级相差八倍先疑单位**：与中位数相差约 8 倍或 1/8 的点优先标为录入或单位错误。
6. **覆盖要写清**：列出分析了哪些序列与文件。

## 五、输出契约字段
| 字段 | 类型 | 要求 |
| :--- | :--- | :--- |
| `case_id` | string | 与输入一致 |
| `status` | string | `completed` |
| `anomaly_report` | object | 每个序列的异常与前后摘要 |
| `total_anomalies` | integer | 异常总数 |
| `coverage` | object | 已分析序列与文件 |

## 六、实例演练
五个读数，其中 99.0 明显偏高。
```json
{"values": [10.0, 12.0, 11.5, 10.8, 99.0]}
```
引擎输出（节选）：
```json
{"total_anomalies": 1}
```

## 七、常见失败对照
| 情形 | 处置 |
| :--- | :--- |
| 少于四个点 | 检测器无法运行，如实说明 |
| 全部数值相同 | SD 与 MAD 为零，报告无异常 |
| 连续三个以上偏高点 | 标为可能的真实机制 |
| 只有 Excel 或 MATLAB 文件 | 在 coverage 中说明未解析 |
| 同列混用单位 | 先提示单位问题再做统计 |
| 用户要求直接剔除 | 给出敏感性表，保留原始数据 |

## 八、交付前自检
- [ ] 所有序列写入 coverage
- [ ] 三个检测器均已报告
- [ ] 剔除前后摘要齐全
- [ ] 归因标注为假设
- [ ] 原始数据完整保留
- [ ] `--mode check` 返回 passed: true

## 九、参考对照表

### 检测器判定树 (l05)

| 检测器 | 公式 | 触发 |
| :--- | :--- | :--- |
| Z 分数 | (x−均值)/SD | 绝对值>3.0（n<10 时 2.5） |
| 修正 Z | 0.6745(x−中位数)/MAD | 绝对值>3.5 |
| IQR 围栏 | Q1−1.5IQR、Q3+1.5IQR | 落在围栏外 |

共识规则：两个及以上检测器命中，或修正 Z 单独命中。小样本里 Z 分数最弱，因为离群点自己抬高了 SD。

## 小样本规则
少于 4 个点不运行任何检测器；4–9 个点时 Z 阈值降至 2.5，因为极端值会抬高 SD 而把自己淹没，此时以修正 Z（MAD）为主。所有值相同时 SD 与 MAD 为零，应明确写“无法检测”。
对于多列或多表数据，逐列独立计算统计量并标注所属文件名与列名，禁止跨列混合计算。

### 归因所需证据 (l05)

| 归因 | 典型特征 | 需要的证据 |
| :--- | :--- | :--- |
| 仪器漂移 | 长序列首尾异常 | 校准记录、空白漂移 |
| 污染或制备 | 孤立尖峰 | 制备记录、重复测量 |
| 录入或单位错误 | 约 8 倍或 1/8 | 仪器原始文件 |
| 真实物理机制 | 连续三点以上 | 独立测量验证 |
措辞用“与……一致”，并写明何种证据可以确认。

## 报告写法
每个序列写明：n、异常个数、命中的检测器、剔除前后摘要，以及一句结论是否改变。结论不变也是有价值的结果。
若存在仪器漂移或单位跳变嫌疑，务必附上对应的原始时间戳或行号定位，方便实验人员回查原始记录、校准日志、空白对照、标准品读数与前处理批次信息。
所有异常归因结论均须附带待核查证据清单，严禁在未核实前直接删除原始观测。

## 十、诚实与可追溯
`/app/output/result.json` 中每个数值、标签与结论都必须能回溯到 `/input` 的具体文件、行或段落；证据缺失时写入 `not_assessed` / `not_reported` 并列入 `uncertainties`，严禁臆造，且不得改动原始输入。
