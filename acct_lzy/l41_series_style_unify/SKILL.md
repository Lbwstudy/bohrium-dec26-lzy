---
name: lzy-series-style-unify
description: "Expert decision-tree and lightweight verifier for 系列科研图表风格统一 (challenge-c6011c12) with strict contract templates."
---

# 系列科研图表风格统一 (`lzy-series-style-unify` / `challenge-c6011c12`)

## Expert Mandate
This skill provides an **Expert Decision-Tree + Lightweight Verifier + Contract Template** workflow (`checklists/decision_tree.md`, `engine/verifier.py`, `templates/output_template.json`) for **系列科研图表风格统一** (`challenge-c6011c12`).

## Input Audit & Template Loading
1. Run `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/inspect.json`.
2. Read `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), and `checklists/decision_tree.md`.
3. Load `templates/output_template.json` so every required output key is preserved.

## Decision-Tree Execution
- Unify font family, palette, line width, legend placement, and axis styling across all figures
- Preserve underlying data values
- Verify visual consistency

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
