# Expert Rubric Gate — l06_lit_data_standardize

- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv` files.
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
- Never fabricate missing evidence; disclose limitations and unresolvable items explicitly.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
