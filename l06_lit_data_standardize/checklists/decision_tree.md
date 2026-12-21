# Decision Tree: Literature Data Standardization

1. **Unit Check**: Known unit -> convert to target unit keeping `raw_value`/`raw_unit`. Unknown unit -> `unknown_unit_queue`.
2. **Deduplication Key**: `(paper_id, condition, metric)`. Never merge if `condition` differs.
3. **Lineage**: Emit rule ID (`U1`, `D1`, `Q1`) for every row.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
