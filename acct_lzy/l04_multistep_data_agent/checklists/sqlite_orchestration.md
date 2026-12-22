# SQLite Multi-Table Orchestration

- Inspect `sqlite_master` for all user tables; record table names and row counts in Stage 1.
- Never alter the original `.sqlite` file; work in memory or `/app/work/`.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
