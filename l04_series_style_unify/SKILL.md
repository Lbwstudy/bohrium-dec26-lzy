---
name: l04-series-style-unify
description: 科研绘图·系列图的素材与风格统一 (challenge-c6011c12) — Harbor Skill with 3-phase intake, deterministic domain execution, and output_contract verification.
---

# 科研绘图·系列图的素材与风格统一 (`challenge-c6011c12`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting; never assume file contents from labels.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and domain rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 model requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40 and refine iteratively.
4. **Concrete Case Grounding**: Deliver unified editable `.svg` files, reusable `style_registry.json` & `asset_stage_mapping.json`, `style_audit.json`, and `/app/output/result.json`. Strictly preserve original scientific labels, layout orientation, and exact node counts.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```
Inspect `/app/work/intake_manifest.json` to confirm `case_id`, all `output_contract` required fields, and every input file's encoding/schema.

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/unify_series.py --input-dir /input --out-dir /app/output
```
1. Freeze canonical `style_registry.json` (font-family, Okabe-Ito palette, stroke-width) and `asset_stage_mapping.json`.
2. Transform all input `.svg` files consistently while preserving every `<text>` label and exact XML node count.
3. Verify `before_nodes == after_nodes` (`parity_ok: true`) in `style_audit.json`.
**Important**: After running `unify_series.py`, inspect `/app/output/result.json` against `/input/case.json`'s `output_contract` and enrich any case-specific narrative/evidence fields directly from `/input/` without fabricating data.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- No PNG renderer installed: deliver valid editable SVGs and note PNG preview status honestly.
