## Localized Edit & Non-Drift Protocol (l43)
1. **Zone Partitioning**: Define `keep_zones` (untouched panels, axes, legends) vs `edit_zones` bounding boxes for `v1 -> v2 -> v3`.
2. **Call Image-Editing Model**: Check `environment/resources.yaml` for the raster image-editing model. Pass the prior version + strict local-edit prompt forbidding changes outside `edit_zones`.
3. **Non-Drift Diff QA**: Compare untouched regions against the prior version; regenerate if global style or untouched panels drifted.
