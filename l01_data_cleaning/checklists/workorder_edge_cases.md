# Workorder Edge Cases (Aggregate Table Transcriptions)

## 1. Revision 2 Scope
- Inputs are published aggregate table transcriptions with injected storage/encoding faults, a data dictionary, and a cleaning workorder.
- Do NOT infer population parameters or invent missing `quality-gold.md` files.

## 2. Audit Trail Format
Every modified or flagged cell must record: `row_index`, `column`, `raw_value`, `rule_id`, and `action_taken`.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
