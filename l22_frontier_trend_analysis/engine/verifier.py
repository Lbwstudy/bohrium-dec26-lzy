#!/usr/bin/env python3
"""Expert verifier for l22_frontier_trend_analysis (challenge-073af7d3)."""
import argparse
import json
import pathlib
from typing import Any


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted(p.name for p in input_dir.rglob("*") if p.is_file()) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_trends(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    by_year: dict[str, int] = {}
    ms, ds, pairs = set(), set(), set()
    for p in obj.get("papers", []):
        yr = str(p.get("year", "unknown"))
        by_year[yr] = by_year.get(yr, 0) + 1
        m, d = p.get("method"), p.get("domain")
        if m and d:
            ms.add(m); ds.add(d); pairs.add((m, d))
    gaps = [[m, d] for m in sorted(ms) for d in sorted(ds) if (m, d) not in pairs]
    return {"case_id": obj.get("case_id", "unknown"), "status": "ok", "yearly_counts": by_year, "empty_method_domain_cells": gaps}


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
    ap = argparse.ArgumentParser(description="l22 expert frontier trend verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_trends(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
