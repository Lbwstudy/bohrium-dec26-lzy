# Decision Tree: Experimental Anomaly Interpretation

1. **Locate**: Scan all `.xlsx` sheets and `.csv` files with Modified Z-score (MAD > 3.5).
2. **Stratify**:
   - `observed_data_anomaly`: numeric deviation in input.
   - `plausible_mechanism_hypothesis`: bounded physical/computational hypothesis.
   - `unconfirmed_needs_wet_check`: requires new benchtop verification.
3. **Preserve Ambiguities**: Record any unit/method/threshold ambiguity in `uncertainties`.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
