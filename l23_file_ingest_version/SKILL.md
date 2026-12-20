---
name: lzy-file-ingest-version
description: "Expert decision-tree and lightweight verifier for 科研文件接入、元数据抽取与版本管理 (challenge-2bfd9194) with strict contract templates."
---

# 科研文件接入、元数据抽取与版本管理 (`lzy-file-ingest-version` / `challenge-2bfd9194`)

## Expert Mandate
This skill provides an **Expert Decision-Tree + Lightweight Verifier + Contract Template** workflow (`checklists/decision_tree.md`, `engine/verifier.py`, `templates/output_template.json`) for **科研文件接入、元数据抽取与版本管理** (`challenge-2bfd9194`).

## Input Audit & Template Loading
1. Run `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/inspect.json`.
2. Read `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), and `checklists/decision_tree.md`.
3. Load `templates/output_template.json` so every required output key is preserved.

## Decision-Tree Execution
- Inventory file types, sizes, hashes, and directory hierarchy
- Detect duplicate files and version diffs
- Warn explicitly on unreadable/restricted files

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
