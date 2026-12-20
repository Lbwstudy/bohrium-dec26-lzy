# Expert Decision Tree — 实验方案可行性评估与风险审计 (`challenge-2e2c5820`)

## Core Invariants
- Evaluate technical, safety, cost, and timeline feasibility separately
- Flag single-point-of-failure bottlenecks
- Propose concrete fallback plans

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Unverified reagent availability | Disclose explicitly & apply conservative fallback |
| Conflicting biosafety requirements | Disclose explicitly & apply conservative fallback |
