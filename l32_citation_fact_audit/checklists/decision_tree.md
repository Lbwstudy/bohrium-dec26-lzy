# Expert Decision Tree — 引文真实性与事实核查审计 (`challenge-cbe96f01`)

## Core Invariants
- Verify every in-text citation against reference list and source facts
- Flag misattributed claims, swapped numbers, or orphan citations
- Never fabricate missing DOIs

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Secondary citations misrepresenting primary paper | Disclose explicitly & apply conservative fallback |
| Year/author mismatches | Disclose explicitly & apply conservative fallback |
