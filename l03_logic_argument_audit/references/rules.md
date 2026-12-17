# 论文论证与章节一致性审查 Skill (`challenge-16d4414d`) — Domain Rules & Reference Tables

## Core Grounding
Actual full scientific text audit. Do NOT misclassify intentional controls, explicitly stated assumptions, or attributed third-party views as defects.

## Reference Matrix
| Check | Guardrail |
|---|---|
| Cross-section `n=` | Flag mismatch between Abstract and Methods/Results |
| Causal overclaim | Skip sentences with limitation/control/attribution markers |

## Pre-Submission Checklist
- [ ] `case_id` in `/app/output/result.json` matches `/input/case.json`.
- [ ] Every field in `output_contract` is present and non-placeholder.
- [ ] All referenced output artifacts exist and are non-empty.
- [ ] Uncertainty and missing/degraded sources are stated honestly.
