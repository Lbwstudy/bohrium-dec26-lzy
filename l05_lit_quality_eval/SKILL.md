---
name: l05-lit-quality-eval
description: 文献研究质量评价 (challenge-bace1c46) — Harbor Skill with 3-phase intake, deterministic domain execution, and output_contract verification.
---

# 文献研究质量评价 (`challenge-bace1c46`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting; never assume file contents from labels.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and domain rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 model requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40 and refine iteratively.
4. **Concrete Case Grounding**: 4-dimension structured quality appraisal. NEVER fabricate quality grades from an abstract alone when full text is unavailable — mark `ABSTAIN / INSUFFICIENT_EVIDENCE`.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```
Inspect `/app/work/intake_manifest.json` to confirm `case_id`, all `output_contract` required fields, and every input file's encoding/schema.

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/eval_lit_quality.py --input-dir /input --out /app/output/result.json
```
1. Evaluate all 4 dimensions: `study_design`, `evidence_sufficiency`, `risk_of_bias`, `reporting_completeness`.
2. Anchor every judgment to provided text.
3. If `full_text_available` is false, emit `ABSTAIN` on `risk_of_bias` and `reporting_completeness`.
**Important**: After running `eval_lit_quality.py`, inspect `/app/output/result.json` against `/input/case.json`'s `output_contract` and enrich any case-specific narrative/evidence fields directly from `/input/` without fabricating data.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Abstract-only paper: abstain on methods/bias dimensions rather than guessing.
