# Expert Decision Tree — 科学图表结构化阅读与定量解读 (`challenge-f35e4ca5`)

## Core Invariants
- Inspect every panel image directly before reading summaries
- Build panel inventory (axes, units, scale, legend, error bars)
- Tag occluded/cropped regions as not_visually_resolvable

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Logarithmic axes or broken-axis panels | Disclose explicitly & apply conservative fallback |
| Caption-vs-figure discrepancies | Disclose explicitly & apply conservative fallback |
