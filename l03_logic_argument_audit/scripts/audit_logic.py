#!/usr/bin/env python3
"""Phase 2 Audit: Claim-Evidence Traceability Matrix & Logical Consistency Audit."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit logical consistency and claim-evidence alignment.")
    ap.add_argument("--doc", required=True)
    ap.add_argument("--findings-override")
    ap.add_argument("--out-dir", default="/app/output")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    txt = Path(args.doc).read_text(encoding="utf-8", errors="replace")

    findings: list[dict[str, Any]] = []
    matrix: list[dict[str, Any]] = []
    for li, ln in enumerate(txt.splitlines(), start=1):
        ls = ln.strip()
        if not ls:
            continue
        if re.search(r"(?i)\b(proves?|causes?|demonstrates? causal|证实|因果)\b", ls):
            matrix.append({"line": li, "claim": ls[:180], "status": "needs_causal_evidence_check"})
            if re.search(r"(?i)(observational|correlat|cross-sectional|相关性)", txt):
                findings.append({
                    "id": f"log_{len(findings)+1}", "category": "insufficient_evidence", "severity": "major",
                    "locator": f"Line {li}", "quote": ls[:160],
                    "issue": "Strong causal wording used in a study containing observational/correlational design.",
                    "suggestion": "Soften to associative wording (e.g., 'is associated with').",
                })
    if not re.search(r"(?i)(limitation|threat to validity|局限)", txt):
        findings.append({
            "id": f"log_{len(findings)+1}", "category": "advisory", "severity": "minor",
            "locator": "Discussion", "quote": "",
            "issue": "No explicit Limitations section or discussion found.",
            "suggestion": "Add a concise Limitations paragraph.",
        })

    if args.findings_override and Path(args.findings_override).is_file():
        findings.extend(json.loads(Path(args.findings_override).read_text(encoding="utf-8-sig")).get("findings", []))

    out_mat = out_dir / "claim_evidence_matrix.json"
    out_mat.write_text(json.dumps({"claims": matrix}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    out_json = out_dir / "audit_findings.json"
    out_json.write_text(json.dumps({"findings": findings}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = ["# Logic & Argumentation Audit Report", f"- Claims traced: **{len(matrix)}** | Findings: **{len(findings)}**", ""]
    for f in findings:
        md.append(f"- **[{f['severity'].upper()} | {f['category']}]** `{f['locator']}`: {f['issue']} *(Suggestion: {f['suggestion']})*")
    out_md = out_dir / "review_report.md"
    out_md.write_text("\n".join(md) + "\n", encoding="utf-8")

    summary = {
        "status": "completed",
        "artifacts": {"claim_evidence_matrix_json": str(out_mat), "audit_findings_json": str(out_json), "review_report_md": str(out_md)},
        "metrics": {"claims_traced": len(matrix), "findings_count": len(findings)},
        "limitations": [],
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, **summary["metrics"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
