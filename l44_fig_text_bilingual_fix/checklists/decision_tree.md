# Expert Decision Tree — 图表错别字修复与中英双语精准替换 (`challenge-f2630d48`)

## Core Invariants
- Build verbatim original_span -> exact_target_text diff table
- Verify crisp CJK strokes (no garbled glyphs) and level EN/ZH baseline
- Preserve background texture

## Failure-Mode & Fallback Table
| Edge Case | Required Action |
| :--- | :--- |
| Tight label boxes after ZH->EN expansion | Disclose explicitly & apply conservative fallback |
| Rotated axis-title text | Disclose explicitly & apply conservative fallback |
