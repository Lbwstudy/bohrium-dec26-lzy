---
name: lzy-patent-tech-search
description: "Expert decision-tree and lightweight verifier for 专利技术检索与权利要求对比 (challenge-ad3e9357) with strict contract templates."
---

# 专利技术检索与权利要求对比 (`lzy-patent-tech-search` / `challenge-ad3e9357`)

## Expert Mandate
This skill provides an **Expert Decision-Tree + Lightweight Verifier + Contract Template** workflow (`checklists/decision_tree.md`, `engine/verifier.py`, `templates/output_template.json`) for **专利技术检索与权利要求对比** (`challenge-ad3e9357`).

## Input Audit & Template Loading
1. Run `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/inspect.json`.
2. Read `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), and `checklists/decision_tree.md`.
3. Load `templates/output_template.json` so every required output key is preserved.

## Decision-Tree Execution
- Map technical features to IPC/CPC classification codes
- Build claim-element prior-art overlap matrix
- Preserve exact patent publication numbers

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
