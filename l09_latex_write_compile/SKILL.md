---
name: l09-latex-write-compile
description: Audit LaTeX projects for balanced environments, undefined refs/cites, and template compliance.
---

# 写作13｜LaTeX 写作与编译 (`product-arena-07-865de7e4`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40.
4. **Concrete Grounding**: Deliver compilable .tex output matching template requirements; report missing packages or undefined refs honestly.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/latex_audit_compile.py --input-dir /input --out /app/output/result.json
```
1. Check balanced `\begin{...}/\end{...}` and undefined `\ref` against `\label`.
2. Compile if TeX engine is available.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Missing TeX binary or style file: report honestly without fabricating PDF.
