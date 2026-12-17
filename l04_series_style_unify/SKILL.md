---
name: series-figure-style-unify-skill
description: Freeze a reusable style_registry.json and harmonize multi-figure series dimensions, borders, palette, and panel labels.
---
# Series Figure Style Unification Skill
1. `python3 scripts/intake.py --case-json /input/case.json --out /app/work/intake.json`
2. `python3 scripts/unify_series.py --spec <spec.json> --out-dir /app/output`
3. `python3 scripts/verify_and_package.py --case-json /input/case.json --summary-json /app/output/summary.json --out-result /app/output/result.json`
