---
name: lzy-local-edit-version-guard
description: "Expert decision-tree for localized raster figure edits across v1 -> v2 -> v3 with keep_zones vs edit_zones non-drift protection."
---

# 多版本图稿局部修改与防漂移保护 (`lzy-local-edit-version-guard` / `challenge-0000dcf9`)

## Expert Mandate
This skill provides an **Expert Decision-Tree + Image-Editing QA** workflow for **多版本图稿局部修改与防漂移保护** (`challenge-0000dcf9`).

## Input Audit & Template Loading
1. Run `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/inspect.json`.
2. Inspect `/input/task.md`, `/input/case.json`, `environment/resources.yaml` (image-editing model), and all input `.png`/`.jpg` figures.
3. Run `python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diagnostics.json` (`work_only`: never dump toy SVGs into `/app/output/`).

## Localized Edit & Non-Drift Protocol (l43)
1. **Zone Partitioning**: Define `keep_zones` (untouched panels, axes, legends) vs `edit_zones` bounding boxes for `v1 -> v2 -> v3`.
2. **Call Image-Editing Model**: Check `environment/resources.yaml` for the raster image-editing model. Pass the prior version + strict local-edit prompt forbidding changes outside `edit_zones`.
3. **Non-Drift Diff QA**: Compare untouched regions against the prior version; regenerate if global style or untouched panels drifted.

## Contract Validation Gate
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/check_report.json
```
Confirm `"passed": true` before finishing.

## Integrity & Edge-Case Checklist
- Preserve 100% of input scientific relationships, labels, and numeric values without fabrication.
- Visually inspect every generated or redrawn output against the source image before final delivery.
- Disclose any occluded regions, aspect-ratio constraints, or residual limitations honestly in result.json.
