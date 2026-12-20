# Expert Decision Tree — 假设检验前置的统计分析与解读 (`challenge-c0e1e220`)

## Core Invariants
- Run Shapiro-Wilk normality and Levene variance checks before parametric tests
- Report effect size alongside exact p-value and CI
- Inspect SQLite foreign keys before joins

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Non-normal small-sample groups requiring Mann-Whitney U or Kruskal-Wallis | Disclose explicitly & apply conservative fallback |
| Unbalanced group sizes | Disclose explicitly & apply conservative fallback |
