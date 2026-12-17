#!/usr/bin/env python3
"""Phase 1 Intake: Extract full manuscript text with locators from PDF/MD/TEX/TXT (citation-fact-verification-skill)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def extract_contract(case_data: dict[str, Any]) -> list[str]:
    oc = case_data.get("output_contract")
    if isinstance(oc, dict):
        if isinstance(oc.get("required_fields"), list):
            return [str(x) for x in oc["required_fields"]]
        for k in ("fields", "properties"):
            if isinstance(oc.get(k), dict):
                return list(oc[k].keys())
        return [str(k) for k in oc.keys()]
    if isinstance(oc, list):
        return [str(x) for x in oc]
    return []


def read_doc(p: Path) -> str:
    if p.suffix.lower() == ".pdf":
        import pymupdf  # type: ignore
        doc = pymupdf.open(str(p))
        txt = "\n".join(f"--- Page {i+1} ---\n" + pg.get_text("text") for i, pg in enumerate(doc))
        doc.close()
        return txt
    return p.read_text(encoding="utf-8", errors="replace")


def main() -> int:
    ap = argparse.ArgumentParser(description="Phase 1 manuscript intake.")
    ap.add_argument("--case-json", default="/input/case.json")
    ap.add_argument("--input-dir")
    ap.add_argument("--out", default="/app/work/intake.json")
    args = ap.parse_args()

    cp = Path(args.case_json)
    case_data = json.loads(cp.read_text(encoding="utf-8-sig")) if cp.is_file() else {}
    in_dir = Path(args.input_dir) if args.input_dir else (cp.parent if cp.is_file() else Path("/input"))

    docs = []
    if in_dir.is_dir():
        for p in sorted(in_dir.rglob("*")):
            if p.is_file() and p.name not in ("case.json", "task.md") and p.suffix.lower() in (".pdf", ".md", ".txt", ".tex"):
                t = read_doc(p)
                docs.append({"path": str(p), "chars": len(t), "excerpt": t[:24000]})

    rep = {
        "ok": True, "skill": "citation-fact-verification-skill",
        "case_id": case_data.get("case_id") or case_data.get("id") or "unknown_case",
        "required_output_fields": extract_contract(case_data),
        "docs": docs,
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "case_id": rep["case_id"], "docs": len(docs)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
