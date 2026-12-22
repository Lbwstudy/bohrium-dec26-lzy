# 多文档七维可比性审计规范 (l18)

## 一、七维可比性门禁
逐一核对：`dataset`、`split`、`units`、`material`、`pollutant`、`budget`、`protocol`。
- 只要任意一维出现 2 个及以上不同非空取值，立即判定 `comparable: false`，并将该维度写入 `metric_incomparabilities`。
- 禁止跨不可比组别做“方法 A 优于方法 B”的直接排名结论。

## 二、矛盾归因模板
当同指标数值存在分歧时，按以下优先级归因：
1. **数据集/划分差异**（`dataset`/`split` 不同）；
2. **单位或量纲差异**（`units` 未统一）；
3. **实验条件/预算差异**（`material`/`pollutant`/`budget` 不同）；
4. **方法本身差异**（上述维度均一致时，方可视为方法性能差异）。
