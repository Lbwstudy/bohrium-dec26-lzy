# Expert Decision Tree — 专利技术检索与权利要求对比 (`challenge-ad3e9357`)

## Core Invariants
- Map technical features to IPC/CPC classification codes
- Build claim-element prior-art overlap matrix
- Preserve exact patent publication numbers

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Patent family duplicates across jurisdictions | Disclose explicitly & apply conservative fallback |
| Expired vs active legal status | Disclose explicitly & apply conservative fallback |
