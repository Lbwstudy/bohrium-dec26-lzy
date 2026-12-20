# Expert Decision Tree — 多版本图稿局部修改与防漂移保护 (`challenge-0000dcf9`)

## Core Invariants
- Define explicit keep_zones vs edit_zones bounding boxes for v1 -> v2 -> v3
- Diff untouched regions to guarantee zero unintended drift
- Verify target edit

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Global style shift during local raster edit | Disclose explicitly & apply conservative fallback |
| Legend/axis accidental alteration | Disclose explicitly & apply conservative fallback |
