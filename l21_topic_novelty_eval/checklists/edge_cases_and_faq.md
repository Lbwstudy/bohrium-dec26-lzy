# 参考规范与输出契约 / Reference & Output Contract
- 严格保留 `/input` 中的原始文献标识、DOI 与来源标签，不编造未提供的远程检索结果或人工复核记录。
- 中间诊断日志写入 `/app/work/`，最终交付 `/app/output/result.json`（含 `case_id`、`status`、`result`、`evidence`、`uncertainties`）。
- 仅基于给定有限快照作答，不宣称全网召回率或实时数据库覆盖。
- 交付前运行 `python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json` 确认 `passed: true`。
## Common Reviewer Pitfalls & Fixes
- **Dropping provenance**: Deduplicating without keeping all source database tags loses traceability. Always store a list of `source_provenance`.
- **Single-paper summary**: Multi-document comparison requires a common-field matrix and 6-axis comparability check across all supplied documents.
- **Equating not_reported with low risk**: Missing methodological details must be tagged `not_reported`, never `low`.
- **Unreconciled PRISMA counts**: Always verify `identified - duplicates == screened` and `full_text_assessed == included + sum(exclusion_reasons)`.
