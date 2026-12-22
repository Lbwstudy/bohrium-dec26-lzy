# Decision Tree: Paper Reproducibility Verification

1. **Snapshot Environment**: Record Python version and OS.
2. **Execute Candidates**: Run every `.py` candidate in `/input` and capture JSON `metric`.
3. **Tolerance Gate**: Check `|observed - baseline| <= abs_tol`.
4. **Verdict**: `reproducible`, `partially_reproducible`, or `not_reproducible`.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
