# Expert Decision Tree — 科研实体分类、规范命名与去重 (`challenge-666fefb0`)

## Core Invariants
- Apply canonical naming conventions consistently
- Track duplicate cluster lineage and merge rationale
- Never silently merge distinct entities

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Homonyms across subfields | Disclose explicitly & apply conservative fallback |
| Abbreviation collisions | Disclose explicitly & apply conservative fallback |
