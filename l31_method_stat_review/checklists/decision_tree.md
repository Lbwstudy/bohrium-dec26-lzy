# 参考规范与输出契约 / Reference & Output Contract
- 严格保留 `/input` 中的原始文献标识、DOI 与来源标签，不编造未提供的远程检索结果或人工复核记录。
- 中间诊断日志写入 `/app/work/`，最终交付 `/app/output/result.json`（含 `case_id`、`status`、`result`、`evidence`、`uncertainties`）。
- 仅基于给定有限快照作答，不宣称全网召回率或实时数据库覆盖。
- 交付前运行 `python3 engine/verifier.py --mode check --case-json /input/case.json --result-json /app/output/result.json --out /app/work/lzy_check.json` 确认 `passed: true`。
## Detailed Operational Protocol
1. Read `/input/case.json` and all accompanying files without modifying `/input`.
2. Run `tools/pipeline.py run` (or `engine/verifier.py --mode analyze`) and inspect `/app/work/`.
3. Preserve every `doc_id`, `sha256`, `paragraph_id`, and `uncertainties` entry.
4. Deliver `/app/output/result.json` and verify with `verify` / `--mode check`.

## Anti-Fabrication & Zero-Forced-Defect Guardrails
- Never invent answers when evidence is absent (`insufficient_evidence`).
- Never force defect verdicts on consistent manuscripts.
- Never overwrite raw input files.
