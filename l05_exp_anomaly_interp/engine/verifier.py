#!/usr/bin/env python3
"""实验结果解读与异常定位 engine for challenge-8354c69a"""
import argparse
import csv
import json
import math
import os
import re
import statistics
from pathlib import Path

CID = "challenge-8354c69a"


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


def _outlier_table(vals):
    n = len(vals)
    if n < 4:
        return {}
    mu = sum(vals) / n
    sd = (sum((v - mu) ** 2 for v in vals) / n) ** 0.5
    ordered = sorted(vals)
    mid = ordered[n // 2] if n % 2 else (ordered[n // 2 - 1] + ordered[n // 2]) / 2
    dev = sorted(abs(v - mid) for v in vals)
    mad = dev[n // 2] if n % 2 else (dev[n // 2 - 1] + dev[n // 2]) / 2
    lo, hi = ordered[n // 4], ordered[(3 * n) // 4]
    spread = hi - lo
    marks = {}
    for i, v in enumerate(vals):
        tags = [name for name, cond in (
            ("zscore", sd > 0 and abs(v - mu) / sd > (2.5 if n < 10 else 3.0)),
            ("modified_z", mad > 0 and abs(0.6745 * (v - mid) / mad) > 3.5),
            ("iqr", spread > 0 and (v < lo - 1.5 * spread or v > hi + 1.5 * spread))) if cond]
        if tags:
            marks[i] = tags
    return marks


def _bucket(vals, i, streak):
    centre = sorted(vals)[len(vals) // 2] or 1.0
    ratio = abs(vals[i] / centre)
    if ratio >= 8 or 0 < ratio <= 0.125:
        return "entry_or_unit_error"
    if streak >= 3:
        return "genuine_physical_mechanism"
    if len(vals) >= 6 and (i <= 1 or i >= len(vals) - 2):
        return "instrument_drift"
    return "contamination_or_prep"


def _moments(vals):
    if not vals:
        return {"n": 0}
    mu = sum(vals) / len(vals)
    srt = sorted(vals)
    med = srt[len(srt) // 2] if len(srt) % 2 else (srt[len(srt) // 2 - 1] + srt[len(srt) // 2]) / 2
    return {"n": len(vals), "mean": round(mu, 4), "median": round(med, 4), "sd": round((sum((v - mu) ** 2 for v in vals) / len(vals)) ** 0.5, 4)}


def _gather(ws):
    found = {}
    case = ws["case"]
    for key, seq in (case.get("series") or {}).items() if isinstance(case.get("series"), dict) else []:
        found[str(key)] = [float(x) for x in seq if isinstance(x, (int, float))]
    if isinstance(case.get("values"), list):
        found["values"] = [float(x) for x in case["values"] if isinstance(x, (int, float))]
    for rel, rows in ws["tables"].items():
        cols = list(rows[0]) if rows else []
        for col in cols:
            nums = []
            for r in rows:
                try:
                    nums.append(float(r[col]))
                except (TypeError, ValueError):
                    pass
            if len(nums) >= max(4, len(rows) // 2):
                found[rel + ":" + col] = nums
    return found


def analyze(ws):
    data = _gather(ws)
    out, grand = {}, 0
    for name, vals in data.items():
        marks = _outlier_table(vals)
        keep = sorted(i for i, t in marks.items() if len(t) > 1 or "modified_z" in t)
        streak, hits = 0, []
        for i in keep:
            streak = streak + 1 if i - 1 in keep else 1
            hits.append({"index": i, "value": vals[i], "methods": marks[i], "attribution_hypothesis": _bucket(vals, i, streak), "evidence_required": True})
        out[name] = {"anomalies": hits, "with_outliers": _moments(vals), "without_outliers": _moments([v for j, v in enumerate(vals) if j not in keep]),
                     "raw_observations_preserved": len(vals)}
        grand += len(hits)
    return {"anomaly_report": out, "total_anomalies": grand, "coverage": {"series_analysed": sorted(data), "csv_files": sorted(ws["tables"])},
            "note": "Attribution labels are hypotheses; nothing is deleted from the raw data."}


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
