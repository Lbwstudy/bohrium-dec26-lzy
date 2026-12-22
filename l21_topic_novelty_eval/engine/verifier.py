#!/usr/bin/env python3
"""选题新颖性评估 engine for challenge-041f89c5"""
import argparse
import csv
import json
import math
import os
import re
import statistics
from pathlib import Path

CID = "challenge-041f89c5"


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
    prop = case.get("proposal") or case
    prop = prop if isinstance(prop, dict) else {}
    prior = [w for w in (case.get("prior_works") or case.get("documents") or []) if isinstance(w, dict)]

    def _toks(d):
        return set(re.findall(r"[a-zA-Z]{4,}", " ".join(str(d.get(k, "")) for k in ("title", "abstract", "problem", "method", "dataset", "evaluation")).lower()))

    pt = _toks(prop)
    ranked = []
    for w in prior:
        wt = _toks(w)
        sh, dist = sorted(pt & wt), sorted(pt - wt)
        ranked.append({"prior_id": w.get("id") or w.get("title", "prior"), "overlap_jaccard": round(len(sh) / max(1, len(pt | wt)), 4),
                       "shared_terms": sh[:15], "distinct_proposed_terms": dist[:15]})
    ranked.sort(key=lambda x: -x["overlap_jaccard"])
    dims = {d: ("present" if prop.get(d.replace("_novelty", "")) else "not_explicitly_specified")
            for d in ("problem_novelty", "methodological_novelty", "dataset_setting_novelty", "evaluation_novelty")}
    return {"novelty_dimensions": dims, "closest_prior_works": ranked[:5],
            "scope_note": "Strictly bounded to provided local corpus; no global novelty claims."}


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
