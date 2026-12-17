---
name: logic-argument-audit-skill
description: Build a Claim-Evidence Traceability Matrix and audit causal overclaiming, scope drift, and missing limitations.
---
# Logic & Argumentation Audit Skill
1. `python3 scripts/intake.py --case-json /input/case.json --out /app/work/intake.json`
2. `python3 scripts/audit_logic.py --doc <manuscript> --out-dir /app/output`
3. `python3 scripts/verify_and_package.py --case-json /input/case.json --summary-json /app/output/summary.json --out-result /app/output/result.json`
