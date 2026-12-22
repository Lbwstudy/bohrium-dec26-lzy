# 中英排版检查表 / CJK layout checklist (l44)

## Width
Chinese glyph = 2 cells, Latin letter or digit = 1 cell. `温度` (4 cells) -> `Temperature` (11 cells) grows 2.75 times.

## Layout rules
- One font family per figure, sans-serif.
- Bilingual labels: Chinese first unless the case says otherwise; stack on two lines when the single-line width exceeds the original box.
- Line spacing about 1.2 of the font size.
- Keep the original anchor (centre or left edge) and baseline.
- Rotated axis titles: wrap before shrinking below legible size.

## Glyph and symbol checks
- No placeholder squares, no merged strokes.
- `μm`, `°C`, `±`, `×`, `α β γ`, `→`, `%`, `CO₂`, `m²` appear as real symbols.
- Unit spacing follows the original figure.

## Typical model faults
| Fault | Correction sentence |
| :-- | :-- |
| `um` instead of `μm` | "write the micro sign μ" |
| garbled Chinese | "plain sans-serif Chinese font, large clear strokes" |
| extra language added | "Chinese only" / "English only" |
| background changed | "edit text only, keep background and shapes" |

Report each checked label in `result.json`.

## Language-Policy & Symbol Preservation Rules
- **Chinese-only (`zh`)**: Every label must be Chinese; remove leftover English words unless they are standard chemical/unit symbols (`pH`, `DNA`, `mV`).
- **English-only (`en`)**: Every label must be English; zero leftover Chinese characters.
- **Bilingual (`bilingual`)**: Both languages must appear in the exact order specified by the case table, with matching font family and balanced line spacing.
- **Scientific Symbols**: Always preserve `μm`, `°C`, `±`, `×`, `α`, `β`, `γ`, `CO₂`, `H₂O`, and `m²` verbatim; never degrade `μ` to `u` or `°C` to `oC`.
