# Expert Decision Tree — 纳米出版物(Nanopublication)三元组构建 (`product-arena-09-0e8befd4`)

## Core Invariants
- Structure assertion, provenance, and publicationInfo graphs
- Validate RDF/JSON-LD subject-predicate-object triples
- Bind DOIs and timestamps

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Negated or conditional assertions | Disclose explicitly & apply conservative fallback |
| Missing ontology URIs | Disclose explicitly & apply conservative fallback |
