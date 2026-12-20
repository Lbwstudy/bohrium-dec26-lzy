# Expert Decision Tree — 多约束实验参数优化与可行域搜索 (`challenge-ec02b694`)

## Core Invariants
- Check hard physical/safety constraints before ranking candidates
- Report infeasible vs feasible region boundaries
- Quantify Pareto trade-offs

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Empty feasible region requiring constraint relaxation report | Disclose explicitly & apply conservative fallback |
| Flat objective plateaus | Disclose explicitly & apply conservative fallback |
