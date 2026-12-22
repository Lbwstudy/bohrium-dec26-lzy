# Stage Manifest & Cross-Stage Reconciliation

- Every stage logs `stage_id`, `status`, `row_count`, and `artifact_sha256`.
- `reconciled` is `true` only when `clean_rows <= raw_rows` and every reported statistic traces to Stage 3.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
