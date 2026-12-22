#!/usr/bin/env python3
"""公式推演与数学验证 engine for challenge-7c37626c"""
import argparse
import csv
import json
import math
import os
import re
import statistics
from pathlib import Path

CID = "challenge-7c37626c"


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


SAFE_NS = {"sin": math.sin, "cos": math.cos, "tan": math.tan, "exp": math.exp, "log": math.log, "sqrt": math.sqrt, "pi": math.pi, "e": math.e, "abs": abs}


def analyze(ws):
    case = ws["case"]
    expr = str(case.get("expression") or case.get("formula") or "")
    tests = [t for t in (case.get("test_points") or case.get("checks") or []) if isinstance(t, dict)]

    def _ev(env):
        if not expr:
            return None
        try:
            return float(eval(expr, {"__builtins__": {}}, {**SAFE_NS, **env}))
        except Exception:
            return None

    checks = []
    for idx, t in enumerate(tests):
        env = {str(k): float(v) for k, v in (t.get("vars") or {}).items() if isinstance(v, (int, float))}
        got, exp = _ev(env), t.get("expected")
        ok = (got is not None and exp is not None and abs(got - float(exp)) <= 1e-4 * max(1.0, abs(float(exp))))
        checks.append({"case": idx, "vars": env, "computed": got, "expected": exp, "passed": ok})
    bounds = [{"probe": "x->0+", "value": _ev({"x": 1e-6})}, {"probe": "x->large", "value": _ev({"x": 1e4})}] if "x" in expr else []
    return {"expression": expr, "verification_checks": checks, "boundary_checks": bounds,
            "all_checks_passed": bool(checks) and all(c["passed"] for c in checks)}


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
