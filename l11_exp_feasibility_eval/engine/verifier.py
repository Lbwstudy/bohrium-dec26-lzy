#!/usr/bin/env python3
"""Expert feasibility verifier for l11_exp_feasibility_eval (challenge-2e2c5820)."""
import argparse
import json
import pathlib
from typing import Any

STATES = ("已具备", "可外协", "需采购", "不具备")


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_feasibility(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    inv = obj.get("inventory", {})
    out = []
    for pl in obj.get("candidate_plans", []):
        reqs = pl.get("required_resources", [])
        res_list, conds, blocks = [], [], []
        for r in reqs:
            st = inv.get(r, "不具备")
            if st not in STATES:
                st = "不具备"
            res_list.append({"resource": r, "state": st})
            if st == "不具备":
                blocks.append(r)
            elif st in ("可外协", "需采购"):
                conds.append(f"{r}:{st}")
        verd = "暂不可行" if blocks else ("有条件可行" if conds else "可行")
        out.append({"version": pl.get("version", "v?"), "verdict": verd, "resources": res_list, "conditions": conds, "blockers": blocks})
    return {"case_id": obj.get("case_id", "unknown"), "status": "ok", "feasibility_reviews": out}


def check_contract(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    res_obj = json.loads(res_p.read_text(encoding="utf-8"))
    errs = []
    if not res_obj.get("case_id"):
        errs.append("Missing case_id")
    if not res_obj.get("status"):
        errs.append("Missing status")
    for k in case_obj.get("output_contract", {}).get("required_fields", []):
        if k not in res_obj:
            errs.append(f"Missing field: {k}")
    return {"passed": len(errs) == 0, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="l11 expert feasibility verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_feasibility(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
