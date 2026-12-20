# Expert Decision Tree — PRISMA系统综述筛选与证据合成 (`challenge-51977f9b`)

## Core Invariants
- Enforce PRISMA count arithmetic: identified - duplicates == screened == excluded + full_text
- Apply PICO screening criteria
- Never silently drop records

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Unresolved screening ties flagged for dual review | Disclose explicitly & apply conservative fallback |
| Missing full-text PDFs | Disclose explicitly & apply conservative fallback |
