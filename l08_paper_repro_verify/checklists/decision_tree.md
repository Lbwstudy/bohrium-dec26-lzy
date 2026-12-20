# Expert Decision Tree — 论文数值结果与代码复现核验 (`challenge-da62e8d4`)

## Core Invariants
- Verify reported metrics against recomputed script outputs within tolerance
- Audit random seed, split, and preprocessing consistency
- Classify discrepancies honestly

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Missing hyperparameter values in paper text | Disclose explicitly & apply conservative fallback |
| Stochastic variance across seeds | Disclose explicitly & apply conservative fallback |
