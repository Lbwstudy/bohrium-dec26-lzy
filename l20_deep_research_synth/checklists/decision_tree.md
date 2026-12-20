# Expert Decision Tree — 深度研究多源证据综合与冲突消解 (`agent-f8fb8bda`)

## Core Invariants
- Decompose research question into verifiable sub-questions
- Bind every claim to verbatim quote + source_id
- Reconcile conflicting evidence explicitly

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Sparse evidence for sub-questions marked insufficient_evidence | Disclose explicitly & apply conservative fallback |
| Circular citations | Disclose explicitly & apply conservative fallback |
