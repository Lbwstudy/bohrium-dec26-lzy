# Expert Decision Tree — 检索覆盖度审计与盲区识别 (`challenge-0467f5db`)

## Core Invariants
- Audit recall against known seed/benchmark papers
- Identify missing synonyms, MeSH terms, or venue/year gaps
- Recommend targeted query expansions

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Overly narrow Boolean AND chains | Disclose explicitly & apply conservative fallback |
| Non-English or regional database omissions | Disclose explicitly & apply conservative fallback |
