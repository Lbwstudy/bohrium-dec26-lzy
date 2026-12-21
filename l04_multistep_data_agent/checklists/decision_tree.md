# Decision Tree: 5-Stage Data Agent Orchestration

1. **Stage 1 (Ingest)**: Hash all input files (SHA-256) and count raw rows.
2. **Stage 2 (Clean)**: Flag sentinel missing (`-999`, `NA`) without mean-imputation.
3. **Stage 3 (Analyze)**: Compute group `n`, mean, SD on cleaned numeric values.
4. **Stage 4 (Visualize)**: Record chart spec / output path.
5. **Stage 5 (Reconcile)**: Verify all counts and numbers match across stages.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
