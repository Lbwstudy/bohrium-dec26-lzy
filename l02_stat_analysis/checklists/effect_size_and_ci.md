# Effect Size, 95% CI, and BH-FDR Reference

## 1. Cohen's d & Interpretation
- `|d| < 0.2`: trivial; `0.2 <= |d| < 0.5`: small; `0.5 <= |d| < 0.8`: medium; `|d| >= 0.8`: large.
- Always report `d` alongside `p` so readers can judge practical significance.

## 2. Benjamini-Hochberg FDR
Sort `m` raw p-values ascending `p_(1) <= ... <= p_(m)`; adjusted `q_(i) = min(1, min_{k>=i} m * p_(k) / k)`.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
