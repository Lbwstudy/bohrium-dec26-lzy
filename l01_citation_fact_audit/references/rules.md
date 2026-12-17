# 论文引用与事实核验 (`challenge-cbe96f01`) — Domain Rules & Reference Tables

## Core Grounding
Actual full scientific text audit. NEVER force or plant defect verdicts when citations are sound; distinguish `supported`, `citation_exists_only`, `unsupported`, `contradicted`, and `source_unavailable`.

## Reference Matrix
| Verdict | Meaning |
|---|---|
| `supported` | Reference exists and aligns with claim |
| `citation_missing_from_refs` | In-text marker absent from bibliography |
| `source_unavailable` | Reference body not provided |

## Pre-Submission Checklist
- [ ] `case_id` in `/app/output/result.json` matches `/input/case.json`.
- [ ] Every field in `output_contract` is present and non-placeholder.
- [ ] All referenced output artifacts exist and are non-empty.
- [ ] Uncertainty and missing/degraded sources are stated honestly.
