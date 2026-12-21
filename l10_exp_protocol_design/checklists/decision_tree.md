# Decision Tree: Protocol Design Audit

1. **Controls**: Must include `positive` and `negative`.
2. **DAG**: Topological sort must visit all steps (`has_cycle == false`).
3. **Budget**: Sum of step costs `<= max_budget`.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
