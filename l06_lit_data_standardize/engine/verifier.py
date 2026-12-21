#!/usr/bin/env python3
"""文献数据标准化 engine for challenge-f4bca185"""
import argparse
import csv
import json
import math
import os
import re
import statistics
from pathlib import Path

CID = "challenge-f4bca185"


def read_workspace(root):
    ws = {"case": {}, "texts": {}, "tables": {}, "jsons": {}}
    if not os.path.isdir(root):
        return ws
    for cur, _dirs, names in os.walk(root):
        for nm in sorted(names):
            fp = Path(cur) / nm
            rel = fp.relative_to(root).as_posix()
            ext = fp.suffix.lower()
            try:
                raw = fp.read_text(encoding="utf-8", errors="replace")
                if ext == ".json":
                    obj = json.loads(raw)
                    if nm in ("case.json", "input.json") and isinstance(obj, dict) and not ws["case"]:
                        ws["case"] = obj
                    else:
                        ws["jsons"][rel] = obj
                elif ext == ".csv":
                    ws["tables"][rel] = list(csv.DictReader(raw.splitlines()))
                elif ext in (".md", ".txt"):
                    ws["texts"][rel] = raw
            except (OSError, ValueError):
                continue
    return ws


def body_text(ws):
    extra = [ws["case"][k] for k in ("manuscript", "text", "draft", "content") if isinstance(ws["case"].get(k), str)]
    return "\n".join(list(ws["texts"].values()) + extra)


FACTORS = {
    "conc": ({"m": 1.0, "mol/l": 1.0, "mm": 1e-3, "mmol/l": 1e-3, "um": 1e-6, "μm": 1e-6, "µm": 1e-6, "umol/l": 1e-6, "nm": 1e-9}, "mol/L"),
    "pressure": ({"pa": 1.0, "kpa": 1e3, "mpa": 1e6, "bar": 1e5, "atm": 101325.0}, "Pa"),
    "time": ({"ms": 1e-3, "s": 1.0, "min": 60.0, "h": 3600.0}, "s"),
    "mass": ({"mg": 1e-6, "g": 1e-3, "kg": 1.0}, "kg"),
    "mass_conc": ({"mg/l": 1e-3, "g/l": 1.0, "ug/l": 1e-6, "μg/l": 1e-6, "kg/m3": 1.0}, "kg/m3"),
    "length": ({"nm": 1e-9, "mm": 1e-3, "cm": 1e-2, "m": 1.0}, "m"),
}
TEMP = {"°c": lambda v: v + 273.15, "c": lambda v: v + 273.15, "k": lambda v: v, "°f": lambda v: (v - 32) * 5 / 9 + 273.15, "f": lambda v: (v - 32) * 5 / 9 + 273.15}
PAT = re.compile(r"^\s*(?P<a>-?\d+(?:\.\d+)?)\s*(?:(?P<pm>±|\+/-)\s*(?P<b>\d+(?:\.\d+)?)|(?P<rng>[–\-]\s*(?P<c>\d+(?:\.\d+)?)))?\s*(?P<u>.*?)\s*$")


def _convert(value, unit):
    key = unit.strip().lower().replace(" ", "")
    if key in TEMP:
        return TEMP[key](value), "K"
    for _family, (table, si) in FACTORS.items():
        if key in table:
            return value * table[key], si
    return None, None


def _parse(raw):
    text = str(raw).strip()
    med = re.match(r"^\s*(-?\d+(?:\.\d+)?)\s*\(\s*IQR\s*(-?\d+(?:\.\d+)?)\s*[–\-]\s*(-?\d+(?:\.\d+)?)\s*\)\s*(.*)$", text, re.I)
    if med:
        return {"value": float(med.group(1)), "spread_kind": "median_iqr", "spread": [float(med.group(2)), float(med.group(3))], "unit": med.group(4)}
    m = PAT.match(text)
    if not m:
        return None
    out = {"value": float(m.group("a")), "unit": m.group("u"), "spread_kind": None, "spread": None}
    if m.group("pm"):
        out["spread_kind"], out["spread"] = "mean_pm_sd", float(m.group("b"))
    elif m.group("rng"):
        out["spread_kind"], out["spread"] = "range", [float(m.group("a")), float(m.group("c"))]
    return out


def analyze(ws):
    case = ws["case"]
    rows = case.get("records") or []
    items = []
    for i, rec in enumerate(rows):
        if isinstance(rec, dict):
            raw = rec.get("raw") or (f"{rec.get('value')} {rec.get('unit', '')}")
            rid = rec.get("id", i)
        else:
            raw, rid = rec, i
        items.append((rid, raw))
    out, anomalies = [], []
    for rid, raw in items:
        parsed = _parse(raw)
        if not parsed:
            anomalies.append({"id": rid, "raw": raw, "reason": "unparseable"})
            continue
        si_val, si_unit = _convert(parsed["value"], parsed["unit"])
        entry = {"id": rid, "raw": raw, "parsed": parsed}
        if si_val is None:
            anomalies.append({"id": rid, "raw": raw, "reason": "unknown_or_non_convertible_unit", "unit": parsed["unit"]})
            entry["si"] = None
        else:
            scale = si_val / parsed["value"] if parsed["value"] else 1.0
            sp = parsed["spread"]
            if parsed["spread_kind"] == "mean_pm_sd":
                sp = sp * scale
            elif isinstance(sp, list):
                sp = [x * scale for x in sp]
            entry["si"] = {"value": round(si_val, 9), "unit": si_unit, "spread": sp, "spread_kind": parsed["spread_kind"]}
        out.append(entry)
    return {"standardized_records": out, "unit_anomalies": anomalies, "counts": {"input": len(items), "standardized": sum(1 for e in out if e.get("si")), "anomalies": len(anomalies)}}


def inspect_workspace(ws, root):
    return {
        "challenge_id": CID,
        "mode": "inspect",
        "input_dir": str(root),
        "case_json_found": bool(ws["case"]),
        "files": sorted(list(ws["texts"]) + list(ws["tables"]) + list(ws["jsons"])),
    }


def check_contract(case_p, res_p):
    cobj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    robj = json.loads(res_p.read_text(encoding="utf-8"))
    problems = []
    for field in cobj.get("output_contract", {}).get("required_fields", []):
        if field not in robj:
            problems.append("Missing field: " + field)
    for field in ("case_id", "status"):
        if not robj.get(field):
            problems.append("Missing " + field)
    return {"passed": not problems, "errors": problems, "case_id": robj.get("case_id")}


def main():
    ap = argparse.ArgumentParser(description=CID + " verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    dest = Path(args.out)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if args.mode == "check":
        cp = Path(args.case_json) if args.case_json else Path(args.input_dir) / "case.json"
        payload = check_contract(cp, Path(args.result_json))
    else:
        ws = read_workspace(args.input_dir)
        if args.mode == "inspect":
            payload = inspect_workspace(ws, args.input_dir)
        else:
            payload = analyze(ws)
            payload.setdefault("case_id", ws["case"].get("case_id", CID + "-case"))
            payload.setdefault("status", "completed")
            payload.setdefault("challenge_id", CID)
    dest.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
