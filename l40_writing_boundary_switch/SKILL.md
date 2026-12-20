---
name: lzy-writing-boundary-switch
description: "Expert decision-tree and lightweight verifier for 科研写作边界切换与受保护片段锁定 (challenge-7817b701) with strict contract templates."
---

# 科研写作边界切换与受保护片段锁定 (`lzy-writing-boundary-switch` / `challenge-7817b701`)

## Expert Mandate
This skill provides an **Expert Decision-Tree + Lightweight Verifier + Contract Template** workflow (`checklists/decision_tree.md`, `engine/verifier.py`, `templates/output_template.json`) for **科研写作边界切换与受保护片段锁定** (`challenge-7817b701`).

## Input Audit & Template Loading
1. Run `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/inspect.json`.
2. Read `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), and `checklists/decision_tree.md`.
3. Load `templates/output_template.json` so every required output key is preserved.

## Decision-Tree Execution
- Lock equations, code/identifiers, verbatim quotes, and citation keys before editing
- Log exact boundary-switch rule IDs
- Prevent mode bleed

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
