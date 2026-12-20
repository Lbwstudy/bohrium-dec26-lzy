---
name: lzy-fig-text-bilingual-fix
description: "Expert decision-tree and lightweight verifier for 图表错别字修复与中英双语精准替换 (challenge-f2630d48) with strict contract templates."
---

# 图表错别字修复与中英双语精准替换 (`lzy-fig-text-bilingual-fix` / `challenge-f2630d48`)

## Expert Mandate
This skill provides an **Expert Decision-Tree + Lightweight Verifier + Contract Template** workflow (`checklists/decision_tree.md`, `engine/verifier.py`, `templates/output_template.json`) for **图表错别字修复与中英双语精准替换** (`challenge-f2630d48`).

## Input Audit & Template Loading
1. Run `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/inspect.json`.
2. Read `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), and `checklists/decision_tree.md`.
3. Load `templates/output_template.json` so every required output key is preserved.

## Decision-Tree Execution
- Build verbatim original_span -> exact_target_text diff table
- Verify crisp CJK strokes (no garbled glyphs) and level EN/ZH baseline
- Preserve background texture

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
