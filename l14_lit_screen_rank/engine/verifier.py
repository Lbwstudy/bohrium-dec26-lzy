#!/usr/bin/env python3
"""Expert verifier for l14_lit_screen_rank (challenge-2dd1f64c)."""
import argparse
import json
import pathlib
from typing import Any


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted(p.name for p in input_dir.rglob("*") if p.is_file()) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_screening(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    facets = [f.lower() for f in obj.get("query_facets", [])]
    excl = [e.lower() for e in obj.get("exclude_terms", [])]
    papers = obj.get("papers", [])
    rows = []
    for p in papers:
        txt = f"{p.get('title', '')} {p.get('abstract', '')}".lower()
        hits = [f for f in facets if f in txt]
        ehits = [e for e in excl if e in txt]
        dec = "exclude" if ehits else ("include" if len(hits) == len(facets) and facets else "needs_human_review")
        reason = f"excluded:{','.join(ehits)}" if ehits else ("matched_all" if dec == "include" else "partial_match")
        rows.append({"id": p.get("id", ""), "score": round(len(hits) / max(1, len(facets)), 3), "decision": dec, "reason": reason})
    rows.sort(key=lambda x: -x["score"])
    return {"case_id": obj.get("case_id", "unknown"), "status": "ok", "total_papers": len(papers), "screened_count": len(rows), "screened": rows}


def check_contract(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    res_obj = json.loads(res_p.read_text(encoding="utf-8"))
    errs = [f"Missing field: {k}" for k in case_obj.get("output_contract", {}).get("required_fields", []) if k not in res_obj]
    if not res_obj.get("case_id"):
        errs.append("Missing case_id")
    if not res_obj.get("status"):
        errs.append("Missing status")
    return {"passed": len(errs) == 0, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="l14 expert lit screening verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_screening(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
