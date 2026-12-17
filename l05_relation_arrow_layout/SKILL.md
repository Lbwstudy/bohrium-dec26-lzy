---
name: relation-arrow-layout-skill
description: Rebuild relation diagrams preserving 100% of nodes and edges while correcting arrow endpoints, semantic arrowheads (activation/inhibition T-bar), and horizontal/vertical layout.
---
# Relation Diagram Arrow & Layout Skill
1. `python3 scripts/intake.py --case-json /input/case.json --out /app/work/intake.json`
2. `python3 scripts/rebuild_relation_diagram.py --spec <spec.json> --out-dir /app/output`
3. `python3 scripts/verify_and_package.py --case-json /input/case.json --summary-json /app/output/summary.json --out-result /app/output/result.json`
