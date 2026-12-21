#!/usr/bin/env python3
"""Expert parameter optimization verifier for l09_exp_param_optim (challenge-ec02b694)."""
import argparse
import json
import pathlib
from typing import Any


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_plans(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    doms = obj.get("parameter_domains", {})
    con = obj.get("contract", {})
    mb = float(con.get("max_budget", 1e9))
    mh = float(con.get("max_hours", 1e9))
    out = []
    for pl in obj.get("candidate_plans", []):
        errs = []
        for k, v in pl.get("params", {}).items():
            if k in doms:
                d = doms[k]
                if isinstance(d, list) and v not in d:
                    errs.append(f"{k}={v} invalid")
                elif isinstance(d, dict) and (v < d.get("min", -1e18) or v > d.get("max", 1e18)):
                    errs.append(f"{k}={v} out of range")
        runs = int(pl.get("runs", 1))
        cost = float(pl.get("cost_per_run", 0.0)) * runs
        hrs = float(pl.get("hours_per_run", 0.0)) * runs
        feas = len(errs) == 0 and cost <= mb and hrs <= mh
        out.append({"version": pl.get("version", "v?"), "feasible": feas, "domain_errors": errs, "total_cost": round(cost, 2), "total_hours": round(hrs, 2)})
    out.sort(key=lambda x: (not x["feasible"], x["total_cost"], x["total_hours"]))
    return {"case_id": obj.get("case_id", "unknown"), "status": "ok", "ranked_plans": out}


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
    ap = argparse.ArgumentParser(description="l09 expert param optim verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_plans(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
