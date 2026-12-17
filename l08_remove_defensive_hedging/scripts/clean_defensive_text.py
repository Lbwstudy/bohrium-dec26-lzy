#!/usr/bin/env python3
"""Phase 2 Core: Remove redundant defensive hedging while strictly protecting scientific boundaries."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

PROTECTED_PAT = re.compile(r"(non-randomized|observational|negative result|null result|limitation|small sample|cannot establish causality|非随机|阴性结果|局限|样本量)", re.I)
HEDGING_PAT = re.compile(r"(applies to all cases.*however|it should be noted that readers must remain skeptical|needless to say|all possible confounders|所有情况都适用|读者应继续存疑)", re.I)


def main() -> int:
    ap = argparse.ArgumentParser(description="Clean redundant defensive hedging while preserving scientific boundaries.")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--out-dir", default="/app/output")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    case_data = json.loads((in_dir / "case.json").read_text(encoding="utf-8")) if (in_dir / "case.json").is_file() else {}
    draft = case_data.get("manuscript_text", "")
    sentences = [s.strip() for s in re.split(r"(?<=[.!?。！？])\s*", draft) if s.strip()]

    kept, change_log = [], []
    for idx, s in enumerate(sentences):
        if PROTECTED_PAT.search(s):
            kept.append(s)
        elif HEDGING_PAT.search(s):
            change_log.append({"sentence_index": idx, "action": "removed_redundant_hedging", "original": s})
        else:
            kept.append(s)

    revised = " ".join(kept)
    (out_dir / "revised_draft.md").write_text(revised, encoding="utf-8")
    result = {
        "case_id": case_data.get("case_id", "unknown"),
        "status": "completed",
        "revised_draft": revised,
        "change_log": change_log,
        "artifacts": {"revised_draft": str(out_dir / "revised_draft.md")},
    }
    (out_dir / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "kept": len(kept), "removed": len(change_log)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
