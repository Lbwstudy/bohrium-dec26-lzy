# Multi-Sheet .xlsx XML Inspection

- Parse `xl/sharedStrings.xml` and every `xl/worksheets/sheet*.xml` using stdlib `zipfile` + `xml.etree.ElementTree`.
- Report exact `workbook:sheet` coordinates for every flagged anomaly.


## Common Pitfalls & Remediation
- **Silent coercion**: Converting missing codes or unknown units without logging breaks auditability. Always quarantine or flag explicitly.
- **Unreconciled summaries**: Reporting row counts or totals in prose that differ from the structured output. Always compute summaries directly from the final table.
- **Overclaiming**: Treating prospective plans or unconfirmed hypotheses as observed experimental facts. Keep epistemic tiers strictly separated.
