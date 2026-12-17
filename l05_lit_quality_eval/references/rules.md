# 文献研究质量评价 (`challenge-bace1c46`) — Domain Rules & Reference Tables

## Core Grounding
4-dimension structured quality appraisal. NEVER fabricate quality grades from an abstract alone when full text is unavailable — mark `ABSTAIN / INSUFFICIENT_EVIDENCE`.

## Reference Matrix
| Dimension | Full Text Present | Abstract Only |
|---|---|---|
| `study_design` | Assessed | `LOW` / provisional |
| `risk_of_bias` | Assessed | `ABSTAIN` |

## Pre-Submission Checklist
- [ ] `case_id` in `/app/output/result.json` matches `/input/case.json`.
- [ ] Every field in `output_contract` is present and non-placeholder.
- [ ] All referenced output artifacts exist and are non-empty.
- [ ] Uncertainty and missing/degraded sources are stated honestly.
