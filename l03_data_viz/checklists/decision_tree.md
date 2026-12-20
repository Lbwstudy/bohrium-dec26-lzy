# Expert Decision Tree — 科研数据可视化与矢量出图 (`challenge-9562cc8d`)

## Core Invariants
- Match chart type to distribution and variable cardinality
- Use colorblind-safe Okabe-Ito palette and editable SVG text
- Include axis units and sample sizes

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Zero-variance columns or extreme outliers distorting linear scale | Disclose explicitly & apply conservative fallback |
| Overlapping tick labels | Disclose explicitly & apply conservative fallback |
