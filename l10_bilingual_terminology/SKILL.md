---
name: l10-bilingual-terminology
description: Audit, build, and maintain bilingual scientific terminology libraries outputting all 7 contract files with strict evidence provenance.
---

# 科研写作｜专业领域中英术语库建设 (`challenge-4ca18f1d`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40.
4. **Concrete Grounding**: Offline materials only; never fabricate terms to meet a target count; use exact status taxonomy (`missing`, `unread`, `access_failed`, `concept_mismatch`).

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/manage_terminology.py --input-dir /input --out-dir /app/output
```
1. Separate verified `terms.json` from `pending.json`.
2. Output all 7 contract files (`terms.json`, `pending.json`, `sources.json`, `evidence.json`, `changes.json`, `run-log.json`, `summary.md`).

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Missing source or concept mismatch: route to `pending.json` with exact status.
