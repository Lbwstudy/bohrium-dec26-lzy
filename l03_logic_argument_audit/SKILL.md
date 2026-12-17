---
name: l03-logic-argument-audit
description: 论文论证与章节一致性审查 Skill (challenge-16d4414d) — Harbor Skill with 3-phase intake, deterministic domain execution, and output_contract verification.
---

# 论文论证与章节一致性审查 Skill (`challenge-16d4414d`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting; never assume file contents from labels.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and domain rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 model requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40 and refine iteratively.
4. **Concrete Case Grounding**: Actual full scientific text audit. Do NOT misclassify intentional controls, explicitly stated assumptions, or attributed third-party views as defects.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```
Inspect `/app/work/intake_manifest.json` to confirm `case_id`, all `output_contract` required fields, and every input file's encoding/schema.

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/audit_logic.py --input-dir /input --out /app/output/result.json
```
1. Index canonical sections (`Abstract`, `Introduction`, `Methods`, `Results`, `Discussion`, `Conclusion`).
2. Check cross-section `n=` sample-size consistency (e.g. Abstract vs Results).
3. Guard against false positives on sentences with `control`, `assuming`, `limitation`, or `et al.`.
**Important**: After running `audit_logic.py`, inspect `/app/output/result.json` against `/input/case.json`'s `output_contract` and enrich any case-specific narrative/evidence fields directly from `/input/` without fabricating data.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Single-section excerpt: mark missing sections as `not_present` without fabricating.
