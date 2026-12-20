# Expert Decision Tree — 曲线图片数据恢复与可编辑矢量重绘 (`challenge-c429b75d`)

## Core Invariants
- Run digitize.py <image> <meta.json> <out_dir> for data.csv (series,x,y) and editable <text> figure.svg
- Inspect debug_overlay.png and override --plot-box/--exclude-box if needed
- Never embed raster in SVG

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Pure CSS colors (#0000ff), log-Y/fraction-Y axes, inner legends, and gridlines | Disclose explicitly & apply conservative fallback |
