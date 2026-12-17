#!/usr/bin/env python3
"""Phase 2 Audit: Methodological & statistical reporting audit (p-values, sample sizes, multiple testing)."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit methodology and statistical reporting.")
    ap.add_argument("--doc", required=True)
    ap.add_argument("--findings-override")
    ap.add_argument("--out-dir", default="/app/output")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    txt = Path(args.doc).read_text(encoding="utf-8", errors="replace")

    findings: list[dict[str, Any]] = []
    pvals = [float(x) for x in re.findall(r"(?i)\bp\s*[=<>]\s*(0?\.\d+|1\.0+)", txt)]
    for pv in pvals:
        if pv > 1.0 or pv < 0.0:
            findings.append({"id": f"m_{len(findings)+1}", "category": "factual_error", "severity": "major", "locator": "Results", "issue": f"Invalid p-value {pv} outside [0, 1].", "suggestion": "Verify reported p-value."})
    if len(pvals) >= 4 and not re.search(r"(?i)(fdr|bonferroni|holm|benjamini|multiple comparison|校正)", txt):
        findings.append({"id": f"m_{len(findings)+1}", "category": "insufficient_evidence", "severity": "major", "locator": "Methods/Results", "issue": f"{len(pvals)} p-values reported without mentioning multiple-comparison correction.", "suggestion": "Report FDR or Bonferroni correction."})
    if re.search(r"(?i)technical replicate", txt) and not re.search(r"(?i)biological replicate", txt):
        findings.append({"id": f"m_{len(findings)+1}", "category": "needs_manual_review", "severity": "minor", "locator": "Methods", "issue": "Technical replicates mentioned without clarifying biological sample size n.", "suggestion": "Explicitly state independent biological n."})

    if args.findings_override and Path(args.findings_override).is_file():
        findings.extend(json.loads(Path(args.findings_override).read_text(encoding="utf-8-sig")).get("findings", []))

    out_json = out_dir / "audit_findings.json"
    out_json.write_text(json.dumps({"p_values_found": len(pvals), "findings": findings}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = ["# Methodology & Statistical Audit Report", f"- p-values scanned: **{len(pvals)}** | Findings: **{len(findings)}**", ""]
    for f in findings:
        md.append(f"- **[{f['severity'].upper()} | {f['category']}]** `{f['locator']}`: {f['issue']} *(Suggestion: {f['suggestion']})*")
    out_md = out_dir / "review_report.md"
    out_md.write_text("\n".join(md) + "\n", encoding="utf-8")

    summary = {
        "status": "completed",
        "artifacts": {"audit_findings_json": str(out_json), "review_report_md": str(out_md)},
        "metrics": {"p_values_found": len(pvals), "findings_count": len(findings)},
        "limitations": [],
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, **summary["metrics"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
