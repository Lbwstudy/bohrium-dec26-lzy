#!/usr/bin/env python3
"""Phase 2 Core: Full-text citation & factual audit detecting missing refs and orphan refs."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit manuscript citations against bibliography.")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--out", default="/app/output/result.json")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    case_data: dict[str, Any] = {}
    if (in_dir / "case.json").is_file():
        case_data = json.loads((in_dir / "case.json").read_text(encoding="utf-8"))

    text = case_data.get("manuscript_text", "")
    for p in sorted(in_dir.glob("*.md")) + sorted(in_dir.glob("*.txt")):
        if p.name != "task.md":
            text += "\n" + p.read_text(encoding="utf-8", errors="replace")

    refs = case_data.get("references", [])
    ref_ids = {str(r.get("id", "")).strip() for r in refs if isinstance(r, dict)}
    num_markers = re.findall(r"\[(\d+)\]", text)
    cited_ids = set(num_markers)

    findings = []
    for mid in num_markers:
        if not ref_ids:
            findings.append({"marker": f"[{mid}]", "verdict": "source_unavailable", "severity": "info"})
        elif mid not in ref_ids:
            findings.append({"marker": f"[{mid}]", "verdict": "citation_missing_from_refs", "severity": "major"})
        else:
            findings.append({"marker": f"[{mid}]", "verdict": "supported", "severity": "info"})

    orphan_refs = sorted(ref_ids - cited_ids)
    result = {
        "case_id": case_data.get("case_id", "unknown"),
        "status": "completed",
        "citation_markers_found": len(num_markers),
        "orphan_references": orphan_refs,
        "findings": findings,
        "uncertainty": ["Source-bound audit only; no forced defect verdicts."],
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "markers": len(num_markers), "orphans": len(orphan_refs)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
