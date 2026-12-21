#!/usr/bin/env python3
"""文献筛选与排序 engine for challenge-2dd1f64c"""
import argparse
import csv
import json
import math
import os
import re
import statistics
from pathlib import Path

CID = "challenge-2dd1f64c"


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


RIGOR = {"rct": 1.0, "randomized": 1.0, "cohort": 0.7, "case-control": 0.6, "cross-sectional": 0.45, "review": 0.3, "case report": 0.2}


def _mentions(term, blob):
    return re.search(re.escape(str(term)), blob, re.I) is not None


def _grade(cand, rules):
    blob = " ".join(str(cand.get(k, "")) for k in ("title", "abstract", "design"))
    why = []
    floor = rules.get("year_min")
    if floor and cand.get("year") and int(cand["year"]) < int(floor):
        why.append("year<%s" % floor)
    why += ["excluded_term:%s" % t for t in rules.get("exclude") or [] if _mentions(t, blob)]
    designs = [d.lower() for d in rules.get("allowed_designs") or []]
    if designs and str(cand.get("design", "")).lower() not in designs:
        why.append("design_not_allowed")
    why += ["missing_include_term:%s" % t for t in rules.get("include") or [] if not _mentions(t, blob)]
    pico = rules.get("pico") or {}
    hits = {k: bool(v) and _mentions(v, blob) for k, v in pico.items()}
    cover = sum(hits.values()) / len(hits) if hits else (0.2 if why else 0.5)
    n = float(cand.get("n") or 0)
    parts = (
        0.40 * cover,
        0.30 * RIGOR.get(str(cand.get("design", "")).lower(), 0.4),
        0.15 * (min(1.0, math.log10(n + 1) / 3.5) if n else 0.2),
        0.15 * max(0.0, min(1.0, (int(cand.get("year") or 2000) - 2010) / 16)),
    )
    return {"id": cand.get("id"), "score": round(sum(parts), 4), "pico_coverage": cover, "pico_hits": hits,
            "exclusion_reasons": why, "decision": "exclude" if why else "include"}


def analyze(ws):
    case = ws["case"]
    pool = [c for c in (case.get("candidates") or case.get("records") or case.get("documents") or []) if isinstance(c, dict)]
    graded = [_grade(c, case.get("criteria") or {}) for c in pool]
    keep = sorted((g for g in graded if g["decision"] == "include"), key=lambda g: g["score"], reverse=True)
    drop = [g for g in graded if g["decision"] == "exclude"]
    tally = {}
    for g in drop:
        for r in g["exclusion_reasons"]:
            tally[r.split(":")[0]] = tally.get(r.split(":")[0], 0) + 1
    return {"ranked_shortlist": keep, "excluded": drop,
            "borderline_review_pool": [g for g in drop if len(g["exclusion_reasons"]) == 1 and g["pico_coverage"] >= 0.5],
            "prisma_exclusion_tally": tally, "weights": {"relevance": 0.4, "rigor": 0.3, "sample": 0.15, "recency": 0.15},
            "counts": {"screened": len(graded), "included": len(keep), "excluded": len(drop)}}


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
