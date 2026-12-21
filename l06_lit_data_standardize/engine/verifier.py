#!/usr/bin/env python3
"""Expert verifier for l06_lit_data_standardize (challenge-f4bca185)."""
import argparse
import csv
import json
import pathlib
from typing import Any

UNIT_MAP = {"mg/l": 1.0, "ug/ml": 1.0, "μg/ml": 1.0, "ug/l": 0.001, "μg/l": 0.001, "g/l": 1000.0}


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_lit(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    csvs = sorted(input_dir.rglob("*.csv"))
    kept, merged, quarantine = [], [], []
    seen: dict[tuple[str, str, str], int] = {}

    if csvs:
        with csvs[0].open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
            for idx, r in enumerate(csv.DictReader(fh), start=1):
                pid = str(r.get("paper_id", "")).strip()
                cond = str(r.get("condition", "")).strip()
                met = str(r.get("metric", "")).strip()
                u = str(r.get("unit", "")).strip().lower()
                val = str(r.get("value", "")).strip()
                if u not in UNIT_MAP:
                    quarantine.append({"row": idx, "paper_id": pid, "raw_unit": u, "raw_value": val})
                    continue
                k = (pid, cond, met)
                if k in seen:
                    merged.append({"row": idx, "into": seen[k], "key": list(k)})
                    continue
                seen[k] = idx
                try:
                    sv = round(float(val) * UNIT_MAP[u], 6)
                except ValueError:
                    sv = None
                kept.append({"row": idx, "paper_id": pid, "condition": cond, "metric": met, "raw": val, "std": sv, "unit": "mg/L"})

    return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "kept_records": kept, "duplicates_merged": merged, "unknown_unit_queue": quarantine}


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
    ap = argparse.ArgumentParser(description="l06 expert literature standardization verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_lit(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
