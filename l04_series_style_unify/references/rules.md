# 科研绘图·系列图的素材与风格统一 (`challenge-c6011c12`) — Domain Rules & Reference Tables

## Core Grounding
Deliver unified editable `.svg` files, reusable `style_registry.json` & `asset_stage_mapping.json`, `style_audit.json`, and `/app/output/result.json`. Strictly preserve original scientific labels, layout orientation, and exact node counts.

## Reference Matrix
| Requirement | Verification |
|---|---|
| Node count parity | `before_nodes == after_nodes` in `style_audit.json` |
| Reusable config | `style_registry.json` + `asset_stage_mapping.json` |

## Pre-Submission Checklist
- [ ] `case_id` in `/app/output/result.json` matches `/input/case.json`.
- [ ] Every field in `output_contract` is present and non-placeholder.
- [ ] All referenced output artifacts exist and are non-empty.
- [ ] Uncertainty and missing/degraded sources are stated honestly.
