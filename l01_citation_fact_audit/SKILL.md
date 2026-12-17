---
name: citation-fact-verification-skill
description: Verify in-text citations against bibliography entries, check numerical consistency, and emit evidence-backed audit_findings.json and review_report.md.
---
# Citation & Fact Verification Skill
1. `python3 scripts/intake.py --case-json /input/case.json --out /app/work/intake.json`
2. `python3 scripts/audit_citations.py --doc <manuscript> --out-dir /app/output`
3. `python3 scripts/verify_and_package.py --case-json /input/case.json --summary-json /app/output/summary.json --out-result /app/output/result.json`
