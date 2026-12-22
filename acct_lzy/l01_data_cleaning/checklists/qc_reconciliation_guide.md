# QC Reconciliation & Physical-Bounds Guide

## 1. Physical-Bounds Auditing
- Concentrations (`mg/L`, `μg/mL`, `%`): must be `>= 0` once sentinel missing codes (`-999`) are excluded.
- Percentages: flag values `> 100%` unless explicitly defined as recovery/enrichment ratio.
- pH: flag values outside `[0, 14]`.

## 2. Why Report Reconciliation Matters
A common failure mode is writing "cleaned 120 rows" in prose while the output CSV has 114 rows. Always compute row counts directly from the cleaned table.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
