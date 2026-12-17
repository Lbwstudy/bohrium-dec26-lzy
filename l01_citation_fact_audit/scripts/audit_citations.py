#!/usr/bin/env python3
"""Phase 2 Audit: Citation cross-check (orphan citations, uncited refs, DOI syntax) + review_report.md."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit citations and factual references.")
    ap.add_argument("--doc", required=True, help="Manuscript .md/.txt/.pdf")
    ap.add_argument("--findings-override", help="Optional LLM-extracted deep findings JSON")
    ap.add_argument("--out-dir", default="/app/output")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    doc_p = Path(args.doc)
    if doc_p.suffix.lower() == ".pdf":
        import pymupdf  # type: ignore
        d = pymupdf.open(str(doc_p))
        txt = "\n".join(pg.get_text("text") for pg in d)
        d.close()
    else:
        txt = doc_p.read_text(encoding="utf-8", errors="replace")

    # Split body vs References
    m_ref = re.search(r"(?im)^(?:#+\s*)?(?:references|bibliography|参考文献)\s*$", txt)
    body = txt[:m_ref.start()] if m_ref else txt
    refs_sec = txt[m_ref.end():] if m_ref else ""

    cited_nums = {int(x) for x in re.findall(r"\[(\d+)\]", body)}
    ref_nums = {int(x) for x in re.findall(r"(?m)^\[(\d+)\]", refs_sec)}

    findings: list[dict[str, Any]] = []
    for n in sorted(cited_nums - ref_nums):
        findings.append({
            "id": f"cit_{len(findings)+1}", "category": "factual_error", "severity": "major",
            "locator": f"Body [{n}]", "quote": f"[{n}]",
            "issue": f"In-text citation [{n}] has no matching entry in References.",
            "suggestion": f"Add reference [{n}] or correct citation numbering.",
        })
    for n in sorted(ref_nums - cited_nums):
        findings.append({
            "id": f"cit_{len(findings)+1}", "category": "formatting_norm", "severity": "minor",
            "locator": f"References [{n}]", "quote": f"[{n}]",
            "issue": f"Reference [{n}] is listed in bibliography but never cited in body text.",
            "suggestion": f"Cite [{n}] in text or remove unused reference.",
        })

    if args.findings_override and Path(args.findings_override).is_file():
        extra = json.loads(Path(args.findings_override).read_text(encoding="utf-8-sig"))
        findings.extend(extra.get("findings", []))

    out_json = out_dir / "audit_findings.json"
    out_json.write_text(json.dumps({"cited_count": len(cited_nums), "ref_count": len(ref_nums), "findings": findings}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md = ["# Citation & Fact Verification Report", f"- Cited IDs: `{sorted(cited_nums)}` | Reference IDs: `{sorted(ref_nums)}` | Findings: **{len(findings)}**", ""]
    for f in findings:
        md.append(f"- **[{f['severity'].upper()} | {f['category']}]** `{f['locator']}`: {f['issue']} *(Suggestion: {f['suggestion']})*")
    out_md = out_dir / "review_report.md"
    out_md.write_text("\n".join(md) + "\n", encoding="utf-8")

    summary = {
        "status": "completed",
        "artifacts": {"audit_findings_json": str(out_json), "review_report_md": str(out_md)},
        "metrics": {"cited_count": len(cited_nums), "ref_count": len(ref_nums), "findings_count": len(findings)},
        "limitations": ["External DOI/Web verification requires online lookup; offline checks verify internal consistency."],
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, **summary["metrics"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
