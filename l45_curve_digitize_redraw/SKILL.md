---
name: lzy-curve-digitize-redraw
description: "Expert decision-tree for digitizing 2D line/bar plots via digitize.py with visual axis calibration, data.csv (series,x,y), and editable <text> figure.svg."
---

# 曲线图片数据恢复与可编辑矢量重绘 (`lzy-curve-digitize-redraw` / `challenge-c429b75d`)

## Expert Mandate
Recover visually distinguishable 2D line/bar data from PNG/JPG plots into `data.csv` (`series,x,y`) and truly editable vector `figure.svg` (`<text>` + vector primitives, zero embedded raster).

## Step 1: Inspect Input & Run `digitize.py`
1. Inspect the input image and `meta.json` (axis ticks, scale `linear`/`log`/`fraction`, series colors/types).
2. Run `python3 digitize.py <image_path> <meta_json_path> /app/output`.

## Step 2: Mandatory Visual Calibration Loop
1. Inspect `/app/output/debug_overlay.png` and `/app/output/figure_preview.png` against the source image.
2. If axis spines or inner legends shift the auto-detected box, re-run with `--plot-box x0,y0,x1,y1 --exclude-box lx0,ly0,lx1,ly1`.

## Step 3: Contract & Editability Gate
- Confirm `/app/output/data.csv` (`series,x,y`), `/app/output/figure.svg` (`<text>` present, zero `data:image/`/`<image`), and run:
```bash
python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/check_report.json
```

## Integrity & Edge-Case Checklist
- Preserve 100% of input scientific relationships, labels, and numeric values without fabrication.
- Visually inspect every generated or redrawn output against the source image before final delivery.
- Disclose any occluded regions, aspect-ratio constraints, or residual limitations honestly in result.json.
- Support linear/log/fraction Y-axis and 2D line/bar charts.
- Never embed source PNG/JPG inside figure.svg.
- Confirm exact case_id in /app/output/result.json.
