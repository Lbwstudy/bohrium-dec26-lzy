# Expert Rubric Gate — l20_deep_research_synth

- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv` files.
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
- Never fabricate missing evidence; disclose limitations and unresolvable items explicitly.
## Common Reviewer Pitfalls & Fixes
- **Dropping provenance**: Deduplicating without keeping all source database tags loses traceability. Always store a list of `source_provenance`.
- **Single-paper summary**: Multi-document comparison requires a common-field matrix and 6-axis comparability check across all supplied documents.
- **Equating not_reported with low risk**: Missing methodological details must be tagged `not_reported`, never `low`.
- **Unreconciled PRISMA counts**: Always verify `identified - duplicates == screened` and `full_text_assessed == included + sum(exclusion_reasons)`.
