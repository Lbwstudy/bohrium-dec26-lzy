---
name: lzy-annotation-organize
description: "Expert decision-tree and lightweight verifier for 文献批注整理与可回链知识卡片 (challenge-c050aaed) with strict contract templates."
---

# 文献批注整理与可回链知识卡片 (`lzy-annotation-organize` / `challenge-c050aaed`)

## Expert Mandate
This skill provides an **Expert Decision-Tree + Lightweight Verifier + Contract Template** workflow (`checklists/decision_tree.md`, `engine/verifier.py`, `templates/output_template.json`) for **文献批注整理与可回链知识卡片** (`challenge-c050aaed`).

## Input Audit & Template Loading
1. Run `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/inspect.json`.
2. Read `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), and `checklists/decision_tree.md`.
3. Load `templates/output_template.json` so every required output key is preserved.

## Decision-Tree Execution
- Preserve exact quote-to-page/paragraph anchor backlinks
- Normalize taxonomy tags across documents
- Separate direct quotes from reader commentary

Run the lightweight analyzer:
```bash
python3 engine/verifier.py --mode analyze --input-dir /input --out /app/output/result.json
```
**Output Mode (`direct_output`)**: Write structured domain output to `/app/output/result.json` (plus any required CSV/SVG/JSON artifacts), then enrich with full reasoning.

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
