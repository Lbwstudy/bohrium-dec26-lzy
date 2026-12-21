# Ethics & Time-Budget Audit

- Check sample source, storage, and ethics approval status against project timeline.


## Detailed Verification Checklist
1. Inspect `/input` inventory before running domain logic.
2. Preserve all raw values, units, and source locators.
3. Never fabricate missing measurements, approvals, or citations.
4. Reconcile all counts and totals against the delivered output.
5. Verify `/app/output/result.json` passes the contract check.

## 2. Lead-Time & Booking Window Checks
- Compare reagent delivery lead time and external core-facility booking queue against the project window.
- Flag any unapproved animal or human-subject protocol as a hard blocker (`暂不可行`) or explicit pre-start condition (`有条件可行`).
- Never assume an unlisted instrument is locally available.
- Record exact inventory line references for every blocker and condition.
