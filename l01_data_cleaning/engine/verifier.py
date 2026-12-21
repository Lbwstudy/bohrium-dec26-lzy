#!/usr/bin/env python3
"""Expert decision-tree verifier for l01_data_cleaning (challenge-a0e888fa)."""
import argparse
import csv
import json
import pathlib
import re
import sqlite3
from typing import Any

SENTINEL_MISSING = {"", "na", "n/a", "null", "none", "nan", "-999", "-9999", "missing"}
UNIT_FACTORS = {
    ("ug/ml", "mg/l"): 1.0,
    ("μg/ml", "mg/l"): 1.0,
    ("mg/ml", "mg/l"): 1000.0,
    ("g/l", "mg/l"): 1000.0,
    ("ug/l", "mg/l"): 0.001,
    ("μg/l", "mg/l"): 0.001,
}


def _norm_key(val: str) -> str:
    return re.sub(r"\s+", "", str(val)).upper()


def _classify_cell(raw: str) -> tuple[str, Any]:
    s = str(raw).strip()
    low = s.lower()
    if low in SENTINEL_MISSING:
        return ("SENTINEL_MISSING", None)
    if low.startswith("<"):
        return ("BELOW_LOD", s)
    try:
        num = float(s)
        if num == 0.0:
            return ("TRUE_ZERO", 0.0)
        return ("NUMERIC", num)
    except ValueError:
        return ("TEXT", s)


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def _read_csv_rows(csv_p: pathlib.Path) -> tuple[list[str], list[dict[str, str]]]:
    with csv_p.open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        return (list(reader.fieldnames or []), rows)


def clean_dataset(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    csvs = sorted(input_dir.rglob("*.csv"))
    dbs = sorted(list(input_dir.rglob("*.db")) + list(input_dir.rglob("*.sqlite")))

    sentinel_count, true_zero_count, lod_count = 0, 0, 0
    near_dups, unit_conversions, cleaned_rows = [], [], []
    seen_keys: dict[str, int] = {}

    if csvs:
        headers, rows = _read_csv_rows(csvs[0])
        key_col = headers[0] if headers else "id"
        for idx, row in enumerate(rows, start=1):
            nk = _norm_key(row.get(key_col, f"ROW{idx}"))
            if nk in seen_keys:
                near_dups.append({"row": idx, "duplicate_of": seen_keys[nk], "norm_key": nk})
                continue
            seen_keys[nk] = idx
            new_row = {}
            for k, v in row.items():
                kind, parsed = _classify_cell(v)
                if kind == "SENTINEL_MISSING":
                    sentinel_count += 1
                    new_row[k] = None
                elif kind == "BELOW_LOD":
                    lod_count += 1
                    new_row[k] = parsed
                elif kind == "TRUE_ZERO":
                    true_zero_count += 1
                    new_row[k] = 0.0
                else:
                    new_row[k] = parsed
            unit_raw = str(row.get("unit", "")).strip().lower()
            if (unit_raw, "mg/l") in UNIT_FACTORS and isinstance(new_row.get("value"), (int, float)):
                factor = UNIT_FACTORS[(unit_raw, "mg/l")]
                unit_conversions.append({
                    "row": idx, "raw_value": new_row["value"], "raw_unit": unit_raw,
                    "target_unit": "mg/L", "converted_value": round(new_row["value"] * factor, 6),
                })
            cleaned_rows.append(new_row)
    elif dbs:
        with sqlite3.connect(dbs[0]) as conn:
            tbls = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
            if tbls:
                cur = conn.execute(f"SELECT * FROM {tbls[0]}")
                cols = [d[0] for d in cur.description]
                for r in cur.fetchall():
                    cleaned_rows.append(dict(zip(cols, r)))

    return {
        "case_id": case_obj.get("case_id", "unknown"),
        "status": "ok",
        "qc_summary": {
            "kept_rows": len(cleaned_rows),
            "near_duplicates_removed": len(near_dups),
            "sentinel_missing_preserved": sentinel_count,
            "below_lod_preserved": lod_count,
            "true_zero_preserved": true_zero_count,
            "mean_imputed": 0,
        },
        "near_duplicates": near_dups,
        "unit_conversions": unit_conversions,
        "cleaned_preview": cleaned_rows[:5],
    }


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
    ap = argparse.ArgumentParser(description="l01 expert data cleaning verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "clean", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode in ("analyze", "clean"):
        res = clean_dataset(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
