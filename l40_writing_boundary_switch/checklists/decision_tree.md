# Expert Decision Tree — 科研写作边界切换与受保护片段锁定 (`challenge-7817b701`)

## Core Invariants
- Lock equations, code/identifiers, verbatim quotes, and citation keys before editing
- Log exact boundary-switch rule IDs
- Prevent mode bleed

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Inline math inside prose | Disclose explicitly & apply conservative fallback |
| Nested quotation blocks | Disclose explicitly & apply conservative fallback |
