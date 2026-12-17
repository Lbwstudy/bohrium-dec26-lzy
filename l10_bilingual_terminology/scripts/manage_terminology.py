#!/usr/bin/env python3
"""Phase 2 Core: Bilingual terminology builder/auditor outputting all 7 contract files."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def main() -> int:
    ap = argparse.ArgumentParser(description="Build/audit bilingual terminology table and 7 contract artifacts.")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--out-dir", default="/app/output")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    case_data = json.loads((in_dir / "case.json").read_text(encoding="utf-8")) if (in_dir / "case.json").is_file() else {}
    raw_terms = case_data.get("terms", [])
    terms, pending = [], []
    for t in raw_terms:
        if not isinstance(t, dict):
            continue
        if t.get("status") in ("missing", "unread", "access_failed", "concept_mismatch") or not t.get("evidence_id"):
            pending.append(t)
        else:
            terms.append(t)

    files_map = {
        "terms.json": terms,
        "pending.json": pending,
        "sources.json": case_data.get("sources", []),
        "evidence.json": case_data.get("evidence", []),
        "changes.json": case_data.get("changes", []),
        "run-log.json": {"case_id": case_data.get("case_id", "unknown"), "offline": True},
    }
    artifacts = {}
    for fn, obj in files_map.items():
        p = out_dir / fn
        p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
        artifacts[fn] = str(p)

    sum_p = out_dir / "summary.md"
    sum_p.write_text(f"# Terminology Summary\n\n- Verified terms: {len(terms)}\n- Pending: {len(pending)}\n", encoding="utf-8")
    artifacts["summary.md"] = str(sum_p)

    result = {
        "case_id": case_data.get("case_id", "unknown"),
        "status": "completed",
        "terms_count": len(terms),
        "pending_count": len(pending),
        "artifacts": artifacts,
    }
    (out_dir / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "terms": len(terms), "pending": len(pending)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
