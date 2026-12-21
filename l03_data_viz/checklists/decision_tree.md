# Decision Tree: Chart Selection & Publication Export

1. **Categorical X + Numeric Y** -> Boxplot / Violin + jittered points (or mean ± SD bar with `n=`).
2. **Numeric X + Numeric Y** -> Scatter plot with regression/CI band.
3. **Time / Sequence X + Numeric Y** -> Line plot with shaded error band.
4. **Export**: Always emit `dpi=300` PNG + editable vector SVG (`plt.rcParams["svg.fonttype"] = "none"`).


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
