# SQLite & UCI Snapshot Handling

## 1. Reading SQLite Databases
- Inspect `sqlite_master` for table names and `PRAGMA table_info(table)` for column types.
- Never hardcode table names; discover them dynamically.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
