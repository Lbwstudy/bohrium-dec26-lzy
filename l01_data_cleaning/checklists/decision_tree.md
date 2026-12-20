# Expert Decision Tree — 科研数据清洗与缺失值规范化 (`challenge-a0e888fa`)

## Core Invariants
- Identify missingness mechanism (MCAR/MAR/MNAR) before imputation
- Deduplicate on canonical primary keys and log dropped rows
- Reconcile pre/post row counts

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Empty columns or mixed numeric/string sentinels (NA, -999, N/A) | Disclose explicitly & apply conservative fallback |
| Duplicate records with conflicting timestamps | Disclose explicitly & apply conservative fallback |
