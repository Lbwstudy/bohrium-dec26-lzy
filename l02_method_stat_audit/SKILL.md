---
name: method-statistics-audit-skill
description: Audit research design, p-value validity, multiple-comparison corrections, and replicate reporting with located evidence.
---
# Methodology & Statistics Audit Skill
1. `python3 scripts/intake.py --case-json /input/case.json --out /app/work/intake.json`
2. `python3 scripts/audit_methods.py --doc <manuscript> --out-dir /app/output`
3. `python3 scripts/verify_and_package.py --case-json /input/case.json --summary-json /app/output/summary.json --out-result /app/output/result.json`
