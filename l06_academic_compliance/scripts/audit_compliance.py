#!/usr/bin/env python3
"""Phase 2 Core: Academic compliance & disclosure auditor (ethics, COI, data availability)."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

CHECKS = {
    "ethics_irb": r"\b(ethics|irb|institutional review board|informed consent)\b",
    "data_code_availability": r"\b(data availability|code availability|github\.com|zenodo|figshare)\b",
    "funding_coi": r"\b(conflict of interest|competing interest|funding|grant)\b",
}


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit manuscript academic compliance disclosures.")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--out", default="/app/output/result.json")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    case_data = json.loads((in_dir / "case.json").read_text(encoding="utf-8")) if (in_dir / "case.json").is_file() else {}
    text = case_data.get("manuscript_text", "")
    for p in sorted(in_dir.glob("*.md")) + sorted(in_dir.glob("*.txt")):
        if p.name != "task.md":
            text += "\n" + p.read_text(encoding="utf-8", errors="replace")

    findings = []
    for facet, pat in CHECKS.items():
        if re.search(pat, text, flags=re.I):
            findings.append({"facet": facet, "status": "present"})
        else:
            findings.append({"facet": facet, "status": "missing_disclosure", "severity": "minor"})

    result = {
        "case_id": case_data.get("case_id", "unknown"),
        "status": "completed",
        "findings": findings,
        "uncertainty": ["No forced defect verdicts; style differences are not flagged as violations."],
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "findings": len(findings)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
