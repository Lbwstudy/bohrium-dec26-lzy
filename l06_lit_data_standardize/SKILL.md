---
name: lzy-lit-data-standardize
description: "专家决策树：解析文献中的数值与单位（温度、浓度、压力、时间、质量、长度），换算为 SI 并保留原始值，拆分均值±SD、中位数(IQR)、区间等不确定度写法，隔离无法换算的单位。"
---

# 文献数据标准化 · 专家决策树 (`lzy-lit-data-standardize` / `challenge-f4bca185`)

> 角色设定: 文献数据标准化审校员：保留原始值、换算到 SI、隔离无法换算的条目。

## 一、核心判断
文献数据标准化最常见的失败是直接覆盖原值、把 mM 与 mol/L 混在一起、把 `mean ± SD` 当成单个数，以及对无法识别的单位强行猜测。
本技能为每个条目同时保留原始字符串与 SI 值，并把不确定度拆成类型与数值，无法换算的条目进入 `unit_anomalies` 隔离。

## 二、包内文件
- `engine/verifier.py`：`--mode inspect | analyze | check`。
- `checklists/decision_tree.md`：换算系数表。
- `checklists/uncertainty_parsing_rules.md`：不确定度写法解析规则。
- `templates/output_template.json`：交付 JSON 骨架。

## 三、执行流程
### 第 1 步 盘点输入
```bash
python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/lzy_inspect.json
```
确认 `records` 的形式（字符串或对象）。
### 第 2 步 标准化
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_std.json
```
阅读 `standardized_records`、`unit_anomalies`、`counts`。
### 第 3 步 契约校验
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json
```
要求 `passed: true`。

## 四、判定规则
1. **原始值永远保留**：每条输出都含 `raw` 与解析结果，SI 值是附加字段。
2. **温度换算到开尔文**：°C → K 加 273.15，°F → K 为 (F−32)×5/9+273.15。
3. **浓度到 mol/L，压力到 Pa**：mM=1e-3、μM=1e-6、nM=1e-9；kPa=1e3、MPa=1e6、bar=1e5、atm=101325。
4. **时间到 s，质量到 kg，长度到 m**：ms、min、h；mg、g；nm、mm、cm 均按固定系数。
5. **不确定度要拆写**：`a ± b` 记 mean_pm_sd，`m (IQR x–y)` 记 median_iqr，`x–y` 记 range，并随单位同比例换算。
6. **未知单位隔离**：不在换算表中的单位写入 `unit_anomalies`，不得猜测。

## 五、输出契约字段
| 字段 | 类型 | 要求 |
| :--- | :--- | :--- |
| `case_id` | string | 与输入一致 |
| `status` | string | `completed` |
| `standardized_records` | array | raw、parsed、si |
| `unit_anomalies` | array | id、raw、reason |
| `counts` | object | 输入、已标准化、异常数量 |

## 六、实例演练
三条记录：25 °C、5 mM、12.5 ± 0.8 foo。
```json
{"records": ["25 °C", "5 mM", "12.5 ± 0.8 foo"]}
```
引擎输出（节选）：
```json
{"counts": {"input": 3, "standardized": 2, "anomalies": 1}}
```

## 七、常见失败对照
| 情形 | 处置 |
| :--- | :--- |
| 单位缺失 | 记入 unit_anomalies，原因 unknown_or_non_convertible_unit |
| 同一列混用 mg/L 与 mM | 分别换算到各自的 SI 族，不得相加 |
| 中位数(IQR)写法 | 拆成 median 与 [Q1,Q3] |
| 无法解析的字符串 | 原样保留并标 unparseable |
| μ 符号有三种写法 | 统一识别 μ、µ、u |
| 百分号 | 不属于本换算表，作为异常隔离 |

## 八、交付前自检
- [ ] 每条输出保留原始字符串
- [ ] SI 单位列清楚
- [ ] 不确定度类型已识别
- [ ] 异常条目已隔离并写明原因
- [ ] 没有任何猜测的换算
- [ ] `--mode check` 返回 passed: true

## 九、参考对照表

### 换算系数表 (l06)

| 族 | 基准 | 系数 |
| :--- | :--- | :--- |
| 浓度 | mol/L | M=1, mM=1e-3, μM=1e-6, nM=1e-9 |
| 压力 | Pa | Pa=1, kPa=1e3, MPa=1e6, bar=1e5, atm=101325 |
| 时间 | s | ms=1e-3, s=1, min=60, h=3600 |
| 质量 | kg | mg=1e-6, g=1e-3, kg=1 |
| 质量浓度 | kg/m3 | mg/L=1e-3, g/L=1, μg/L=1e-6 |
| 长度 | m | nm=1e-9, mm=1e-3, cm=1e-2, m=1 |
| 温度 | K | °C+273.15；°F 先减 32 再乘 5/9 |

## 解析边界
仅支持 `数值 [± 数值 | – 数值] 单位` 与 `中位数 (IQR a–b) 单位` 两类写法。科学计数法（如1.2e-3）、百分号与复合单位（mol/(L s)）不在表内，一律写入 unit_anomalies，由人工确认后再补充系数。
所有温度换算均以开尔文 K 为基准，并在输出中同时保留原始摄氏/华氏数值与单位，确保可逆核对。

### 不确定度解析规则 (l06)

- `12.5 ± 0.8 mg/L`：mean_pm_sd，数值与 SD 同乘换算系数。
- `4.2 (IQR 3.1–5.0) mmol/L`：median_iqr，三个数同比例换算。
- `3.1–4.7 kPa`：range，两端同比例换算。
温度是仿射换算，spread 不能直接平移：本技能对温度的 SD 只换单位不加偏移，需要时在 uncertainties 中说明。

## 复核要点
同一列中若混有 mg/L 与 mM，必须按各自的单位族分别换算，二者之间不能直接换算（需要分子量）。缺少分子量时写入 uncertainties。
所有已换算条目均需保留原始数值与单位字符串，便于下游审稿人逐条核对换算系数与有效数字。

## 十、诚实与可追溯
`/app/output/result.json` 中每个数值、标签与结论都必须能回溯到 `/input` 的具体文件、行或段落；证据缺失时写入 `not_assessed` / `not_reported` 并列入 `uncertainties`，严禁臆造，且不得改动原始输入。
