# SQLite-to-Visual 1-to-1 Mapping

- Query `.sqlite`/`.db` tables dynamically and record exact `n` per group in the figure caption/subtitle.
- Never smooth or drop outliers silently when rendering.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
