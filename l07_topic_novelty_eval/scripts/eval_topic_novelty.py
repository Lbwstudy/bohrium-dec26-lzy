#!/usr/bin/env python3
"""Phase 2 Core: Research topic & novelty assessment across 4 deliverables within bounded corpus."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def main() -> int:
    ap = argparse.ArgumentParser(description="Assess research topic novelty and feasibility over bounded corpus.")
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--out", default="/app/output/result.json")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    case_data = json.loads((in_dir / "case.json").read_text(encoding="utf-8")) if (in_dir / "case.json").is_file() else {}
    proposal = str(case_data.get("proposal", ""))
    prior_works = case_data.get("prior_works", [])

    p_tokens = set(proposal.lower().split())
    overlaps = []
    for pw in prior_works:
        if not isinstance(pw, dict):
            continue
        w_tokens = set(str(pw.get("summary", "")).lower().split())
        jaccard = round(len(p_tokens & w_tokens) / max(1, len(p_tokens | w_tokens)), 4)
        overlaps.append({"id": pw.get("id"), "title": pw.get("title"), "lexical_overlap": jaccard})

    result = {
        "case_id": case_data.get("case_id", "unknown"),
        "status": "completed",
        "problem_definition": case_data.get("research_question", proposal[:120]),
        "prior_work_comparison": overlaps,
        "novelty_assessment": {"bounded_corpus_size": len(prior_works), "max_overlap": max((o["lexical_overlap"] for o in overlaps), default=0.0)},
        "feasibility_judgment": {"status": "prospective_bounded", "note": "Requires domain expert confirmation."},
        "uncertainty": ["Bounded corpus only; global novelty is not claimed."],
    }
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "prior_works": len(overlaps)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
