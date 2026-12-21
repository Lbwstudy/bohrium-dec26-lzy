# Decision Tree: Feasibility Review

1. **Resource Triage**: `已具备` / `可外协` / `需采购` / `不具备`.
2. **Verdict**:
   - Any `不具备` -> `暂不可行`.
   - Any `可外协` or `需采购` -> `有条件可行` (list exact conditions).
   - All `已具备` -> `可行`.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
