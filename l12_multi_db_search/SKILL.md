---
name: lzy-multi-db-search
description: "Expert decision-tree and lightweight verifier for 多数据库系统检索与去重合并 (challenge-5c918ff0) with strict contract templates."
---

# 多数据库系统检索与去重合并 (`lzy-multi-db-search` / `challenge-5c918ff0`)

## Expert Mandate
This skill provides an **Expert Decision-Tree + Lightweight Verifier + Contract Template** workflow (`checklists/decision_tree.md`, `engine/verifier.py`, `templates/output_template.json`) for **多数据库系统检索与去重合并** (`challenge-5c918ff0`).

## Input Audit & Template Loading
1. Run `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/inspect.json`.
2. Read `/input/task.md`, `/input/case.json` (`output_contract.required_fields`), and `checklists/decision_tree.md`.
3. Load `templates/output_template.json` so every required output key is preserved.

## Decision-Tree Execution
- Adapt Boolean syntax per database (PubMed/Scopus/WoS/arXiv)
- Deduplicate by DOI/PMID/normalized title and log counts
- Report exact date cutoff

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
