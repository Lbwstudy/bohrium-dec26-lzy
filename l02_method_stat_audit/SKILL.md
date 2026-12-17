---
name: l02-method-stat-audit
description: 研究方法与统计审查 (challenge-9e7302fd) — Harbor Skill with 3-phase intake, deterministic domain execution, and output_contract verification.
---

# 研究方法与统计审查 (`challenge-9e7302fd`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting; never assume file contents from labels.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and domain rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 model requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40 and refine iteratively.
4. **Concrete Case Grounding**: Actual full scientific text audit across 5 facets (`study_design`, `variable_definitions`, `statistical_methods`, `sample_size`, `result_reporting`). NEVER force defect verdicts.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```
Inspect `/app/work/intake_manifest.json` to confirm `case_id`, all `output_contract` required fields, and every input file's encoding/schema.

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/audit_methods_stats.py --input-dir /input --out /app/output/result.json
```
1. Verify all 5 facets against manuscript text.
2. Cross-check `X% (a/b)` arithmetic consistency (flagging mismatch > 1.0 percentage point with exact quote).
3. Detect reported `p`-values, `95% CI`, effect sizes, `n=`, and multiple-comparison corrections.
**Important**: After running `audit_methods_stats.py`, inspect `/app/output/result.json` against `/input/case.json`'s `output_contract` and enrich any case-specific narrative/evidence fields directly from `/input/` without fabricating data.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Missing statistical details in text: mark facet `insufficient_evidence`.
