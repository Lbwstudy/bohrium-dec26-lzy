# Expert Decision Tree — 最新文献追踪与增量更新审计 (`challenge-1e85736f`)

## Core Invariants
- Filter strictly by publication/update window
- Highlight methodological deltas over prior baseline
- Track preprint-to-journal status

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Delayed indexing dates vs online-first dates | Disclose explicitly & apply conservative fallback |
| Retracted or corrigendum notices | Disclose explicitly & apply conservative fallback |
