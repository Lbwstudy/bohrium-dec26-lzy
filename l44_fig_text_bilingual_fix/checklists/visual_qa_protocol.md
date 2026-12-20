## Verbatim Text Replacement & CJK QA Protocol (l44)
1. **Verbatim Diff Table**: Map every `original_span -> exact_target_text` with zero paraphrasing.
2. **Call Image-Editing Model**: Check `environment/resources.yaml` for the raster image-editing model. Pass the source image + verbatim diff table + crisp CJK stroke & background-texture preservation rules.
3. **CJK & Typo QA**: Inspect the output image for garbled strokes, clipped labels, or untranslated leftovers; regenerate if any defect appears.
