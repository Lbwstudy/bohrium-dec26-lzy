# 文字修正判定树 / Text fix decision tree (l44)

For each row `original => target`:

1. **Is the target copied exactly from the case?** If you changed wording, numbers or punctuation, undo it.
2. **Language policy?** `zh` -> Chinese only; `en` -> English only; `bilingual` -> both, in the case's order. If the verifier says `policy_ok: false`, correct the row text before generation.
3. **Symbols and units?** Compare `marks_before` and `marks_after`. Missing marks (`μ`, `°`, `±`, sub/superscripts) must be restored.
4. **Fit?** `needs_wrap: true` -> two lines or 1-2 pt smaller; keep the anchor and baseline.
5. **After generation:** characters identical, strokes complete, no overlap, no clipping, neighbours untouched.

Outcome per row: `yes` (verified in the picture) or `no` (defect remains, describe it). Never write `yes` without looking.

Escalation: a row that fails twice is re-prompted alone, with the sentence "change only the label '<text>'; every other label stays".

## Worked Example (Bilingual + Symbol Fix)
- Row 1: `温度` -> `温度 Temperature` (`cells_before=4`, `cells_after=15`, `growth=3.75`, `needs_wrap=True` -> stack on 2 lines).
- Row 2: `浓度 (um)` -> `浓度 Concentration (μm)` (`μ` preserved, `needs_wrap=True`).
- Result: `clean=True`, both labels stacked cleanly with zero overlap.
