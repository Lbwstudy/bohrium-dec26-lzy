## Visual QA & Image-Editing Protocol (l42)
1. **Node & Edge Lock**: Extract every node label verbatim and build a numbered checklist `[E1: Source -> Target (label)]`.
2. **Call Image-Editing Model**: Check `environment/resources.yaml` for the environment's raster image-generation/editing model. Pass the source image + target layout + `[E1..En]` + negative constraints (`do NOT reverse arrows`, `do NOT collide labels`).
3. **3-Iteration Arrowhead QA**: Inspect the generated image; verify every arrowhead tip and endpoint. Regenerate up to 3x if any arrow is reversed or labels overlap.
4. **Output**: Save ONLY the verified raster image + modification log + `/app/output/result.json` (never dump a toy SVG).
