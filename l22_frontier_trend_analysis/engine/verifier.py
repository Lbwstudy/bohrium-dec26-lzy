#!/usr/bin/env python3
"""研究前沿与趋势分析 engine for challenge-073af7d3"""
import argparse
import csv
import json
import math
import os
import re
import statistics
from pathlib import Path

CID = "challenge-073af7d3"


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


def analyze(ws):
    case = ws["case"]
    recs = [r for r in (case.get("records") or case.get("documents") or case.get("papers") or []) if isinstance(r, dict)]
    annual = {}
    for r in recs:
        y = r.get("year")
        if isinstance(y, int) or (isinstance(y, str) and y.isdigit()):
            annual[int(y)] = annual.get(int(y), 0) + 1
    ys = sorted(annual)
    if not ys:
        return {"annual_volume": {}, "topic_trends": [], "inflection_year": None, "cagr": None,
                "scope_note": "Finite local corpus only; no global extrapolation."}
    mid = case.get("split_year") or ys[len(ys) // 2]
    early_n = sum(v for y, v in annual.items() if y < mid)
    late_n = sum(v for y, v in annual.items() if y >= mid)
    ke, kl = {}, {}
    for r in recs:
        y = int(r.get("year") or mid)
        kws = r.get("keywords") or re.findall(r"[a-zA-Z]{4,}", str(r.get("title", "")).lower())
        tgt = ke if y < mid else kl
        for k in set(str(x).lower() for x in kws):
            tgt[k] = tgt.get(k, 0) + 1
    trends = []
    for k in sorted(set(ke) | set(kl)):
        ec, lc = ke.get(k, 0), kl.get(k, 0)
        br = round((lc + 0.5) / (ec + 0.5), 3)
        cls = "emerging" if br >= 1.5 else ("declining_or_saturated" if br <= 0.67 else "steady")
        trends.append({"keyword": k, "early_count": ec, "late_count": lc, "burst_ratio": br, "trend_class": cls})
    trends.sort(key=lambda x: -x["burst_ratio"])
    span = max(1, ys[-1] - ys[0])
    cagr = round(((annual[ys[-1]] / max(1, annual[ys[0]])) ** (1.0 / span)) - 1.0, 4) if len(ys) >= 2 else 0.0
    infl = max(ys[1:], key=lambda y: annual[y] - annual.get(y - 1, 0)) if len(ys) >= 2 else ys[0]
    return {
        "annual_volume": {str(y): annual[y] for y in ys},
        "balance_check": {"split_year": mid, "early_total": early_n, "late_total": late_n},
        "cagr": cagr, "inflection_year": infl, "topic_trends": trends[:30],
        "scope_note": "Strictly bounded to provided local corpus; no global discipline extrapolation.",
    }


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
