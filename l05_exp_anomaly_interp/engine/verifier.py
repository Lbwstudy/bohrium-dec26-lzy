#!/usr/bin/env python3
"""Expert anomaly verifier for l05_exp_anomaly_interp (challenge-8354c69a)."""
import argparse
import csv
import json
import pathlib
import statistics
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def _parse_xlsx(xp: pathlib.Path) -> dict[str, list[float]]:
    out: dict[str, list[float]] = {}
    with zipfile.ZipFile(xp, "r") as zf:
        for name in sorted(zf.namelist()):
            if name.startswith("xl/worksheets/sheet") and name.endswith(".xml"):
                root = ET.fromstring(zf.read(name))
                vals: list[float] = []
                for v_el in root.iter(f"{NS}v"):
                    if v_el.text:
                        try:
                            vals.append(float(v_el.text))
                        except ValueError:
                            pass
                out[pathlib.Path(name).name] = vals
    return out


def _mad_outliers(nums: list[float], tag: str) -> list[dict[str, Any]]:
    if len(nums) < 4:
        return []
    med = statistics.median(nums)
    mad = statistics.median([abs(x - med) for x in nums])
    hits = []
    for i, x in enumerate(nums, start=1):
        mz = (0.6745 * (x - med) / mad) if mad > 0 else (0.0 if x == med else 99.0)
        if abs(mz) > 3.5:
            hits.append({"source": tag, "index": i, "value": x, "mad_z": round(mz, 3), "tier": "observed_data_anomaly"})
    return hits


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_anomalies(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    hits = []
    for xp in sorted(input_dir.rglob("*.xlsx")):
        for sname, vals in _parse_xlsx(xp).items():
            hits.extend(_mad_outliers(vals, f"{xp.name}:{sname}"))
    for cp_csv in sorted(input_dir.rglob("*.csv")):
        vals = []
        with cp_csv.open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
            for row in csv.reader(fh):
                for c in row:
                    try:
                        vals.append(float(c))
                    except ValueError:
                        pass
        hits.extend(_mad_outliers(vals, cp_csv.name))
    if case_obj.get("values"):
        hits.extend(_mad_outliers([float(x) for x in case_obj["values"] if isinstance(x, (int, float))], "case.json"))
    return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "anomaly_count": len(hits), "anomalies": hits}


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
    ap = argparse.ArgumentParser(description="l05 expert anomaly verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_anomalies(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
