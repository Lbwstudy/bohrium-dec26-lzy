# Expert Decision Tree — 多步科研数据分析流水线 (`agent-6aefb2fd`)

## Core Invariants
- Log input->output schema at every pipeline stage
- Validate intermediate invariants before downstream modeling
- Preserve deterministic seed

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Missing intermediate columns or schema drift | Disclose explicitly & apply conservative fallback |
| Partial stage failure recovery | Disclose explicitly & apply conservative fallback |
