# Expert Decision Tree — 文献实验数据提取与SI单位标准化 (`challenge-f4bca185`)

## Core Invariants
- Convert all reported measurements to canonical SI units
- Bind every extracted value to exact source_id and table/page locator
- Flag ambiguous units

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Mixed unit prefixes (mM vs uM, kcal/mol vs kJ/mol) | Disclose explicitly & apply conservative fallback |
| Missing error-bar definitions (SD vs SEM) | Disclose explicitly & apply conservative fallback |
