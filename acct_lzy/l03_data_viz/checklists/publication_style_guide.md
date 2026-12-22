# Publication Style Guide (Okabe-Ito & Vector SVG)

- **Okabe-Ito Palette**: `#E69F00`, `#56B4E9`, `#009E73`, `#F0E442`, `#0072B2`, `#D55E00`, `#CC79A7`.
- **Clean Spines**: Hide top and right spines; use `tight_layout()`.
- **Vector Gate**: SVG must contain `<text` elements and zero `data:image/` or `<image`.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
