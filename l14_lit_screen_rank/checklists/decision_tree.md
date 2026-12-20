# Expert Decision Tree — 文献筛选排序与纳排准则裁决 (`challenge-2dd1f64c`)

## Core Invariants
- Apply explicit inclusion/exclusion criteria deterministically
- Record exclusion reason code for every rejected record
- Rank included studies by relevance+rigor

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Borderline abstracts requiring full-text flag | Disclose explicitly & apply conservative fallback |
| Missing abstract fields | Disclose explicitly & apply conservative fallback |
