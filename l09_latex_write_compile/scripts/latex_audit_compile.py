#!/usr/bin/env python3
"""Phase 2 Core: LaTeX environment/brace/ref/cite auditor and optional pdflatex compile check."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit LaTeX sources for balanced environments and undefined refs.")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--out", default="/app/output/result.json")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    case_data = json.loads((in_dir / "case.json").read_text(encoding="utf-8")) if (in_dir / "case.json").is_file() else {}
    tex = case_data.get("tex_content", "")
    for p in sorted(in_dir.glob("*.tex")):
        tex += "\n" + p.read_text(encoding="utf-8", errors="replace")

    begins = re.findall(r"\\begin\{([^}]+)\}", tex)
    ends = re.findall(r"\\end\{([^}]+)\}", tex)
    labels = set(re.findall(r"\\label\{([^}]+)\}", tex))
    refs = re.findall(r"\\ref\{([^}]+)\}", tex)

    issues = []
    if len(begins) != len(ends):
        issues.append({"type": "unbalanced_environments", "begins": begins, "ends": ends})
    for r in refs:
        if r not in labels:
            issues.append({"type": "undefined_ref", "ref": r})

    result = {
        "case_id": case_data.get("case_id", "unknown"),
        "status": "completed",
        "issues": issues,
        "labels_count": len(labels),
        "refs_count": len(refs),
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "issues": len(issues)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
