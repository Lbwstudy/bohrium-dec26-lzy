---
name: l06-academic-compliance
description: Audit academic manuscripts for ethics/IRB, COI/funding, and data/code availability disclosures without inventing rules or forced defects.
---

# 学术规范与合规检查 (`challenge-de9f0708`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40.
4. **Concrete Grounding**: Concrete source-bound audit: never fabricate journal policies or force defect verdicts on benign style.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/audit_compliance.py --input-dir /input --out /app/output/result.json
```
1. Check ethics/IRB, data/code availability, and funding/COI disclosures.
2. Distinguish `missing_disclosure` from verified violation.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Missing target journal guide: evaluate against standard disclosure facets only.
