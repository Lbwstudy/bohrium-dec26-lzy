---
name: l08-remove-defensive-hedging
description: Remove ungrounded defensive hedging in manuscripts while strictly preserving necessary scientific limitations, non-randomized design notes, and negative results.
---

# 科研写作·去除稿件中的冗余防御性表达 (`challenge-44dab433`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40.
4. **Concrete Grounding**: Preserve necessary scientific boundaries (non-randomized design, negative results, reported limitations). Accurate drafts may remain unchanged.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/clean_defensive_text.py --input-dir /input --out-dir /app/output
```
1. Classify each sentence into `protected_scientific_boundary` vs `redundant_defensive_hedging`.
2. Remove only ungrounded hedging and log every edit in `change_log`.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Already accurate manuscript: keep unchanged with empty `change_log`.
