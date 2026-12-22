# Expert Rubric Gate — l25_annotation_organize

- Inspect `/input/case.json`, `cases/C0X/input.json`, `common/output-requirements.md`, and raw `.docx`/`.xlsx`/`.sqlite`/`.csv` files.
- Preserve 100% of exact numbers, units, p-values, citations, and `case_id`.
- Never fabricate missing evidence; disclose limitations and unresolvable items explicitly.
## Detailed Operational Protocol
1. Read `/input/case.json` and all accompanying files without modifying `/input`.
2. Run `tools/pipeline.py run` (or `engine/verifier.py --mode analyze`) and inspect `/app/work/`.
3. Preserve every `doc_id`, `sha256`, `paragraph_id`, and `uncertainties` entry.
4. Deliver `/app/output/result.json` and verify with `verify` / `--mode check`.

## Anti-Fabrication & Zero-Forced-Defect Guardrails
- Never invent answers when evidence is absent (`insufficient_evidence`).
- Never force defect verdicts on consistent manuscripts.
- Never overwrite raw input files.
