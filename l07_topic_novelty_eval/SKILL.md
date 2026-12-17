---
name: l07-topic-novelty-eval
description: Evaluate research topics across problem definition, prior work comparison, bounded novelty, and feasibility.
---

# 科研选题与创新性评估 Skill (`challenge-041f89c5`)

## Runtime Contract & Hard Guardrails
1. **Inspect First**: Always read `/input/case.json`, `/input/task.md`, and `environment/resources.yaml` before acting.
2. **Paths & Deliverables**: Scripts live under `/skills/weekly-skill/scripts/` and rules under `/skills/weekly-skill/references/rules.md`. Work in `/app/work/`; write final deliverables and `/app/output/result.json` (containing `case_id` and ALL `output_contract` fields).
3. **Budget Discipline**: 64 requests / 900s max — save an honest partial `/app/output/result.json` checkpoint before request 40.
4. **Concrete Grounding**: Bounded multi-source corpus only; neither global completeness/novelty nor completed experiments are claimed.

## 3-Phase Execution Playbook
### Phase 1: Intake
```bash
python3 /skills/weekly-skill/scripts/intake.py --input-dir /input --out /app/work/intake_manifest.json
```

### Phase 2: Domain Execution & Contract Completion
```bash
python3 /skills/weekly-skill/scripts/eval_topic_novelty.py --input-dir /input --out /app/output/result.json
```
1. Deliver all 4 components: `problem_definition`, `prior_work_comparison`, `novelty_assessment`, `feasibility_judgment`.
2. Compute overlap against provided prior works.

### Phase 3: Verification & Packaging
```bash
python3 /skills/weekly-skill/scripts/verify_and_package.py --case-json /input/case.json --result-json /app/output/result.json --out-report /app/work/verify_report.json
```

## Exception & Degradation Matrix
- Empty prior_works: state `bounded_corpus_size: 0` without claiming global novelty.
