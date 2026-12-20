# Expert Decision Tree — 论文论证一致性与逻辑链审计 (`challenge-16d4414d`)

## Core Invariants
- Trace premise -> evidence -> conclusion chain per claim
- Flag unsupported logical leaps or overstated causality
- Record exact section/paragraph locators

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Correlation presented as causation | Disclose explicitly & apply conservative fallback |
| Abstract claims exceeding Results | Disclose explicitly & apply conservative fallback |
