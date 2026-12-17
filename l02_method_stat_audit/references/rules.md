# 研究方法与统计审查 (`challenge-9e7302fd`) — Domain Rules & Reference Tables

## Core Grounding
Actual full scientific text audit across 5 facets (`study_design`, `variable_definitions`, `statistical_methods`, `sample_size`, `result_reporting`). NEVER force defect verdicts.

## Reference Matrix
| Facet | Key Checks |
|---|---|
| `study_design` | Design type, controls, randomization |
| `result_reporting` | `X% (a/b)` arithmetic, p-values, CIs, effect sizes |

## Pre-Submission Checklist
- [ ] `case_id` in `/app/output/result.json` matches `/input/case.json`.
- [ ] Every field in `output_contract` is present and non-placeholder.
- [ ] All referenced output artifacts exist and are non-empty.
- [ ] Uncertainty and missing/degraded sources are stated honestly.
