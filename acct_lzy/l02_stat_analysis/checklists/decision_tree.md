# Decision Tree: Statistical Test & Effect-Size Selection

1. **Data Source**: Load `.sqlite`/`.db` via `sqlite3` or `.csv`/`.json`.
2. **Descriptive Summary**: Compute `n`, `mean`, `sd`, `median`, `iqr` for every group.
3. **Two-Group Comparison**:
   - Default robust parametric: Welch's `t`-test (does not assume equal variance).
   - Skewed / ordinal / small `n`: Mann-Whitney U test.
4. **Mandatory Effect Size**: Always compute `Cohen's d` (pooled SD) and 95% CI.
5. **Multiplicity**: Apply Benjamini-Hochberg FDR when testing multiple endpoints.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
