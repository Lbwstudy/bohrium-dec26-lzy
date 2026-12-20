# Expert Decision Tree — 科研资料库溯源问答 (`challenge-80dd5ddc`)

## Core Invariants
- Answer strictly from local library chunks with inline [doc_id#chunk_id] citations
- Attach verbatim supporting quote
- Return insufficient_evidence when unsupported

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Multi-hop questions requiring 2+ chunks | Disclose explicitly & apply conservative fallback |
| Adversarial questions outside library scope | Disclose explicitly & apply conservative fallback |
