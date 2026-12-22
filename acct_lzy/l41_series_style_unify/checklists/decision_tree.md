# Expert Decision Tree — 系列科研图表风格统一 (`challenge-c6011c12`)

## Core Invariants
- Unify font family, palette, line width, legend placement, and axis styling across all figures
- Preserve underlying data values
- Verify visual consistency

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Mixed aspect ratios across panels | Disclose explicitly & apply conservative fallback |
| CJK + Latin font pairing | Disclose explicitly & apply conservative fallback |
