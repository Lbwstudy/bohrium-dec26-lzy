# 像素漂移审计 / Pixel drift audit (l43)

`--mode compare` counts a pixel as moved when any RGB channel differs by more than 24.

| Field | Meaning | Healthy value |
| :-- | :-- | :-- |
| `changed_outside_pct` | share of moved pixels outside the regions | <= 2.5 |
| `changed_inside_pct` | share of moved pixels inside the regions | >= 0.5 |
| `mean_delta_outside` | average channel change outside | close to 0 |
| `canvas_mismatch` | picture size differs from base | false |
| `roi_share_pct` | how much of the canvas the regions cover | small (a box covering most of the figure hides drift) |

Reading the combinations:
- outside high, inside high: the model changed the target but also redrew other things -> regenerate with a stricter lock sentence.
- outside low, inside low: instruction ignored -> rewrite it.
- outside high, inside low: whole-picture redraw without the requested change -> start again from the previous version.
- outside low, inside high: good; still check visually.

Always copy the numbers into the ledger of `result.json`. If the accepted version has slight drift, state the percentage honestly.

## Worked Thresholds & Multi-Round Example
- **Round 1 (`v0 -> v1`)**: `roi=[80,220,1150,520]`, `changed_outside_pct=0.31%`, `changed_inside_pct=4.20%` -> PASS.
- **Round 2 (`v1 -> v2`)**: `roi=[880,60,1150,170]`, `changed_outside_pct=0.12%`, `changed_inside_pct=11.0%` -> PASS.
- **Round 3 (`v2 -> v3`)**: First attempt `changed_outside_pct=3.90%` -> DRIFT (regenerate with stricter lock list); second attempt `0.40%` -> PASS.

## Cumulative Drift & Non-Regression Checklist
- Compare `v3` against `v0` visually side-by-side: confirm all three requested edits are present simultaneously.
- Confirm Round 1 and Round 2 edits were NOT reverted by Round 3.
- Confirm background texture, axis ticks, and legend alignment remain identical across all versions.
- Record all `--mode compare` metrics (`changed_outside_pct`, `changed_inside_pct`, `mean_delta_outside`) in `result.json`.
