# Decision Tree: Bounded Parameter Optimization

1. **Domain Check**: Every parameter in `v1/v2/v3` must be in `allowed_values` or `[min, max]`.
2. **Arithmetic Check**: `runs * cost_per_run <= max_budget` and `runs * hours_per_run <= max_hours`.
3. **Rank**: Feasible plans first, sorted by cost and hours.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
