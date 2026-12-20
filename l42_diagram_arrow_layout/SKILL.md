---
name: lzy-diagram-arrow-layout
description: "Expert decision-tree for inspecting raster diagrams, verifying directed edges, calling image-editing models, and auditing arrowheads."
---

# 关系图箭头校正与版面重排 (`lzy-diagram-arrow-layout` / `challenge-1233bebf`)

## Expert Mandate
This skill provides an **Expert Decision-Tree + Image-Editing QA** workflow for **关系图箭头校正与版面重排** (`challenge-1233bebf`).

## Input Audit & Template Loading
1. Run `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/inspect.json`.
2. Inspect `/input/task.md`, `/input/case.json`, `environment/resources.yaml` (image-editing model), and all input `.png`/`.jpg` figures.
3. Run `python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diagnostics.json` (`work_only`: never dump toy SVGs into `/app/output/`).

## Visual QA & Image-Editing Protocol (l42)
1. **Node & Edge Lock**: Extract every node label verbatim and build a numbered checklist `[E1: Source -> Target (label)]`.
2. **Call Image-Editing Model**: Check `environment/resources.yaml` for the environment's raster image-generation/editing model. Pass the source image + target layout + `[E1..En]` + negative constraints (`do NOT reverse arrows`, `do NOT collide labels`).
3. **3-Iteration Arrowhead QA**: Inspect the generated image; verify every arrowhead tip and endpoint. Regenerate up to 3x if any arrow is reversed or labels overlap.
4. **Output**: Save ONLY the verified raster image + modification log + `/app/output/result.json` (never dump a toy SVG).

## Contract Validation Gate
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/check_report.json
```
Confirm `"passed": true` before finishing.

## Integrity & Edge-Case Checklist
- Preserve 100% of input scientific relationships, labels, and numeric values without fabrication.
- Visually inspect every generated or redrawn output against the source image before final delivery.
- Disclose any occluded regions, aspect-ratio constraints, or residual limitations honestly in result.json.
