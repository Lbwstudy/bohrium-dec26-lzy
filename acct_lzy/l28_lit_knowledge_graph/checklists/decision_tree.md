# Expert Decision Tree — 文献知识图谱抽取与关系规范化 (`product-arena-10-760d1a0b`)

## Core Invariants
- Normalize entity types and relation predicates
- Attach provenance edge attributes (source_id, confidence, quote)
- Detect contradictory edges

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Coreference across sections | Disclose explicitly & apply conservative fallback |
| N-ary relations requiring reification | Disclose explicitly & apply conservative fallback |
