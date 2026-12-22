#!/usr/bin/env python3
"""实验可行性评估 engine for challenge-2e2c5820"""
import argparse
import csv
import json
import math
import os
import re
import statistics
from pathlib import Path

CID = "challenge-2e2c5820"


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


def _within(need, have):
    ok = isinstance(need, (list, tuple)) and isinstance(have, (list, tuple)) and len(need) == len(have) == 2
    return bool(ok and have[0] <= need[0] and need[1] <= have[1])


def _band(used, cap):
    if used is None or not cap:
        return {"ratio": None, "status": "not_assessed"}
    r = round(used / cap, 3)
    return {"ratio": r, "status": "pass" if r <= 0.9 else ("risk" if r <= 1 else "fail")}


def analyze(ws):
    case = ws["case"]
    plan = case.get("plan") or case.get("experiment") or case
    plan = plan if isinstance(plan, dict) else {}
    table = {}

    gear = plan.get("equipment") or []
    marks = [(g.get("name", "item"), _within(g.get("required_range") or g.get("required"), g.get("available_range") or g.get("available"))) for g in gear]
    share = (sum(1 for _n, ok in marks if ok) / len(marks)) if marks else None
    table["equipment_range"] = {"ratio": share, "status": "not_assessed" if share is None else ("pass" if share == 1 else "risk" if share >= .5 else "fail"),
                                "misfits": [n for n, ok in marks if not ok]}

    cost = None
    if plan.get("reagents"):
        cost = sum(float(r.get("cost", 0)) * float(r.get("qty", 1)) for r in plan["reagents"])
    table["reagent_cost_budget"] = {**_band(cost, plan.get("budget")), "total_cost": cost}

    tl = plan.get("timeline") or {}
    t = _band(tl.get("required_days"), tl.get("available_days"))
    if tl.get("slots_needed") is not None and tl.get("slots_available") is not None and tl["slots_needed"] > tl["slots_available"]:
        t["status"] = "fail"
    table["timeline_booking_capacity"] = t

    d = plan.get("effect_size")
    n = plan.get("n_per_group") or plan.get("replicates") or plan.get("sample_size")
    if d and n:
        required = -(-2 * ((1.96 + 0.8416) / float(d)) ** 2 // 1)
        required = int(required)
        table["statistical_power_replicates"] = {"ratio": round(float(n) / required, 3), "required_n_per_group": required, "planned_n": n,
                                                  "status": "pass" if n >= required else ("risk" if n >= .7 * required else "fail")}
    else:
        table["statistical_power_replicates"] = {"ratio": None, "status": "not_assessed"}

    ctrl = [str(c).lower() for c in plan.get("controls") or []]
    if ctrl:
        joined = " ".join(ctrl)
        pos = any(w in joined for w in ("positive", "阳性", "reference standard"))
        neg = any(w in joined for w in ("negative", "blank", "vehicle", "阴性", "空白"))
        table["controls_confounders"] = {"ratio": (pos + neg) / 2, "status": "pass" if pos and neg else "risk", "positive": pos, "negative": neg}
    else:
        table["controls_confounders"] = {"ratio": None, "status": "not_assessed"}

    sf = plan.get("safety") or {}
    hazards = [str(h).lower() for h in sf.get("hazards", [])]
    approved = " ".join(str(a).lower() for a in sf.get("approvals", []))
    gaps = [h for h in hazards if h not in approved]
    table["safety_compliance"] = ({"ratio": None, "status": "not_assessed"} if not hazards
                                  else {"ratio": round(1 - len(gaps) / len(hazards), 3), "status": "fail" if gaps else "pass", "unapproved_hazards": gaps})

    states = {k: v["status"] for k, v in table.items()}
    live = [s for s in states.values() if s != "not_assessed"]
    blockers = [k for k in ("equipment_range", "safety_compliance") if states[k] == "fail"]
    if not live:
        verdict = "INSUFFICIENT_EVIDENCE"
    elif blockers:
        verdict = "NO_GO"
    elif len(live) < len(states) or any(s in ("risk", "fail") for s in live):
        verdict = "CONDITIONAL_GO"
    else:
        verdict = "GO"
    fixes = {"reagent_cost_budget": "Trim replicate arms or use a cheaper reagent grade",
             "timeline_booking_capacity": "Phase the work and reserve the bottleneck instrument first",
             "statistical_power_replicates": "Raise n per group or accept a larger detectable effect"}
    return {"go_no_go_decision": verdict, "gate_scores": table, "hard_blockers": blockers,
            "risk_matrix": [{"gate": k, "status": s, "severity": "blocker" if k in blockers else "moderate"} for k, s in states.items() if s in ("risk", "fail")],
            "downgrade_plan": [fixes[k] for k, s in states.items() if s in ("risk", "fail") and k in fixes],
            "uncertainties": [k for k, s in states.items() if s == "not_assessed"]}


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
