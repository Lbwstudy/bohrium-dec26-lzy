#!/usr/bin/env python3
"""Expert verifier for l18_multidoc_compare (challenge-95061011)."""
import argparse
import json
import pathlib
from typing import Any

AXES = ("task", "metric", "units", "material", "pollutant", "budget")


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted(p.name for p in input_dir.rglob("*") if p.is_file()) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_compare(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "comparison-workorder.json"
    if not cp.is_file():
        cp = input_dir / "case.json"
    obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    docs = obj.get("documents", [])
    mismatches = []
    if len(docs) >= 2:
        for ax in AXES:
            vals = {str(d.get(ax, "")).strip() for d in docs if d.get(ax) is not None}
            if len(vals) > 1:
                mismatches.append(ax)
    return {"case_id": obj.get("case_id", "unknown"), "status": "ok", "comparable": len(mismatches) == 0 and len(docs) >= 2, "mismatch_axes": mismatches}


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
    ap = argparse.ArgumentParser(description="l18 expert multidoc compare verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_compare(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
