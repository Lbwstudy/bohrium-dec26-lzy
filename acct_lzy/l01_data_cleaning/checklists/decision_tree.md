# Decision Tree: Scientific Data Cleaning (Revision 2)

1. **Encoding & Delimiter Repair**:
   - Strip UTF-8 BOM (`\ufeff`), normalize CRLF, and verify column count per row.
2. **Missingness vs. True Zero Triage**:
   - Token in `{"", "NA", "N/A", "null", "None", "-999", "-9999", "NaN"}` -> `SENTINEL_MISSING` (DO NOT impute).
   - Token starts with `<` (e.g. `<0.05`, `<LOD`) -> `BELOW_LOD` (DO NOT replace with `0`).
   - Numeric `0` or `0.0` -> `TRUE_ZERO` (preserve).
3. **Near-Duplicate Key Resolution**:
   - Normalize primary key: `re.sub(r"\s+", "", key).upper()`.
   - Exact row match -> `EXACT_DUPLICATE`; normalized key match -> `NEAR_DUPLICATE`.
4. **Reversible Unit Conversion**:
   - Record `raw_value`, `raw_unit`, `target_unit`, `factor`, and `converted_value`.
5. **QC Reconciliation**:
   - Verify `input_rows == kept_rows + dropped_duplicates + quarantined_rows`.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.
