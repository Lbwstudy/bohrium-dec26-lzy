# Expert Decision Tree — 多数据库系统检索与去重合并 (`challenge-5c918ff0`)

## Core Invariants
- Adapt Boolean syntax per database (PubMed/Scopus/WoS/arXiv)
- Deduplicate by DOI/PMID/normalized title and log counts
- Report exact date cutoff

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Records missing DOI requiring fuzzy title+year matching | Disclose explicitly & apply conservative fallback |
| Preprint vs published version duplicates | Disclose explicitly & apply conservative fallback |
