# Expert Decision Tree — 关系图箭头校正与版面重排 (`challenge-1233bebf`)

## Core Invariants
- Build numbered [E1: A -> B] edge checklist before image editing
- Call raster image-edit model and visually verify every arrowhead direction
- Zero reversed/crossed arrows

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Landscape-to-portrait reflow collisions | Disclose explicitly & apply conservative fallback |
| Misspelled node labels | Disclose explicitly & apply conservative fallback |
