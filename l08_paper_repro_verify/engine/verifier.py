#!/usr/bin/env python3
"""Expert reproducibility verifier for l08_paper_repro_verify (challenge-da62e8d4)."""
import argparse
import json
import pathlib
import platform
import subprocess
import sys
from typing import Any


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_repro(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    base = case_obj.get("baseline_metric")
    tol = float(case_obj.get("abs_tol", 0.01))
    runs = []
    for sp in sorted(input_dir.glob("*.py")):
        proc = subprocess.run([sys.executable, "-B", str(sp)], capture_output=True, text=True, timeout=30)
        val = None
        if proc.returncode == 0:
            try:
                val = json.loads(proc.stdout.strip()).get("metric")
            except Exception:
                val = None
        ok = val is not None and base is not None and abs(float(val) - float(base)) <= tol
        runs.append({"script": sp.name, "observed": val, "baseline": base, "abs_tol": tol, "within_tolerance": ok})
    return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "env": platform.python_version(), "runs": runs}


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
    ap = argparse.ArgumentParser(description="l08 expert repro verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_repro(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
