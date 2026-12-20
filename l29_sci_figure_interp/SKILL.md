---
name: lzy-sci-figure-interp
description: "Expert decision-tree and lightweight verifier for 科学图表结构化阅读与定量解读 (challenge-f35e4ca5) with strict contract templates."
---

# 科学图表结构化阅读与定量解读 (`lzy-sci-figure-interp` / `challenge-f35e4ca5`)

## Expert Mandate
This skill provides an **Expert Decision-Tree + Lightweight Verifier + Contract Template** workflow (`checklists/decision_tree.md`, `engine/verifier.py`, `templates/output_template.json`) for **科学图表结构化阅读与定量解读** (`challenge-f35e4ca5`).

## Input Audit & Template Loading
1. Run `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/inspect.json`.
2. Read `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), and `checklists/decision_tree.md`.
3. Load `templates/output_template.json` so every required output key is preserved.

## Decision-Tree Execution
- Inspect every panel image directly before reading summaries
- Build panel inventory (axes, units, scale, legend, error bars)
- Tag occluded/cropped regions as not_visually_resolvable

Run the lightweight analyzer:
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diagnostics.json
```
**Output Mode (`work_only`)**: Write diagnostics ONLY to `/app/work/lzy_diagnostics.json` and author final visual/editorial deliverables directly in `/app/output/`.

## Anti-Over-Edit & Integrity Boundaries
- Never fabricate numbers, citations, DOIs, or unverified file paths.
- Preserve exact `case_id` and disclose limitations honestly when evidence is incomplete.

## Contract Validation Gate
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/check_report.json
```
Confirm `"passed": true` before completing the turn.

## Expert Rubric Gate
- Read `checklists/rubric_gate.md` and inspect all raw `.docx`/`.xlsx`/`.sqlite` and `cases/C0X/input.json` materials before finalizing `/app/output/result.json`.
