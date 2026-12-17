---
name: l01-citation-fact-audit
description: 论文引用与事实核验 (challenge-cbe96f01) — Harbor Skill with 3-phase intake, deterministic domain execution, and output_contract verification.
---

# 论文引用与事实核验 (`challenge-cbe96f01`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting; never assume file contents from labels.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and domain rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 model requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40 and refine iteratively.
4. **Concrete Case Grounding**: Actual full scientific text audit. NEVER force or plant defect verdicts when citations are sound; distinguish `supported`, `citation_exists_only`, `unsupported`, `contradicted`, and `source_unavailable`.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```
Inspect `/app/work/intake_manifest.json` to confirm `case_id`, all `output_contract` required fields, and every input file's encoding/schema.

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/audit_citations.py --input-dir /input --out /app/output/result.json
```
1. Extract numbered (`[1]`) and author-year (`(Smith, 2024)`) citation markers with claim context.
2. Cross-check against bibliography (`references` in `case.json` or `## References` section) to detect `citation_missing_from_refs` and `uncited_reference`.
3. When source abstract/excerpt is provided, check lexical & numeric claim alignment.
**Important**: After running `audit_citations.py`, inspect `/app/output/result.json` against `/input/case.json`'s `output_contract` and enrich any case-specific narrative/evidence fields directly from `/input/` without fabricating data.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- No bibliography provided: mark `source_unavailable`, never invent references.
- Sound manuscript: report `clean` with zero forced defects.
