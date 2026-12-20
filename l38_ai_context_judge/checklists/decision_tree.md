# Expert Decision Tree — AI特征的语境判别(应修改/应保留) (`ai-53cb5f80`)

## Core Invariants
- Output ONLY binary '应修改' or '应保留' per candidate anchor
- Protect enumerated methods, definitions, and evidence-bounded comparisons
- Never rewrite source text

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Form-triggered AI markers that serve valid academic functions | Disclose explicitly & apply conservative fallback |
| Scope expansion attempts | Disclose explicitly & apply conservative fallback |
