# Expert Decision Tree — 文献批注整理与可回链知识卡片 (`challenge-c050aaed`)

## Core Invariants
- Preserve exact quote-to-page/paragraph anchor backlinks
- Normalize taxonomy tags across documents
- Separate direct quotes from reader commentary

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Unanchored free-text notes | Disclose explicitly & apply conservative fallback |
| Multi-page spanning quotes | Disclose explicitly & apply conservative fallback |
