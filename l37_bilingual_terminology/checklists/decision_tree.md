# Expert Decision Tree — 材料表征与电化学双语术语库建设 (`challenge-4ca18f1d`)

## Core Invariants
- Audit existing library for duplicates and missing evidence (C01)
- Build offline from brief + source-cards without fabricating network search (C02)
- Maintain stable IDs + changes.json (C03)

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Missing full-text deferred to pending-verification.json | Disclose explicitly & apply conservative fallback |
| Conflicting translations resolved by authority | Disclose explicitly & apply conservative fallback |
