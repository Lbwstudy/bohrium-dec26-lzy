---
name: lzy-fig-text-bilingual-fix
description: "Expert decision-tree for fixing typos/garbled text and exact EN/ZH text replacement in raster figures via image-editing model."
---

# 图表错别字修复与中英双语精准替换 (`lzy-fig-text-bilingual-fix` / `challenge-f2630d48`)

## Expert Mandate
This skill provides an **Expert Decision-Tree + Image-Editing QA** workflow for **图表错别字修复与中英双语精准替换** (`challenge-f2630d48`).

## Input Audit & Template Loading
1. Run `python3 engine/verifier.py --mode inspect --input-dir /input --out /app/work/inspect.json`.
2. Inspect `/input/task.md`, `/input/case.json`, `environment/resources.yaml` (image-editing model), and all input `.png`/`.jpg` figures.
3. Run `python3 engine/verifier.py --mode analyze --input-dir /input --out /app/work/lzy_diagnostics.json` (`work_only`: never dump toy SVGs into `/app/output/`).

## Verbatim Text Replacement & CJK QA Protocol (l44)
1. **Verbatim Diff Table**: Map every `original_span -> exact_target_text` with zero paraphrasing.
2. **Call Image-Editing Model**: Check `environment/resources.yaml` for the raster image-editing model. Pass the source image + verbatim diff table + crisp CJK stroke & background-texture preservation rules.
3. **CJK & Typo QA**: Inspect the output image for garbled strokes, clipped labels, or untranslated leftovers; regenerate if any defect appears.

## Contract Validation Gate
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/check_report.json
```
Confirm `"passed": true` before finishing.

## Integrity & Edge-Case Checklist
- Preserve 100% of input scientific relationships, labels, and numeric values without fabrication.
- Visually inspect every generated or redrawn output against the source image before final delivery.
- Disclose any occluded regions, aspect-ratio constraints, or residual limitations honestly in result.json.
