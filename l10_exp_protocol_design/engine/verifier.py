#!/usr/bin/env python3
"""Expert protocol design verifier for l10_exp_protocol_design (challenge-cf1995b5)."""
import argparse
import json
import pathlib
from collections import deque
from typing import Any


def _detect_cycle(steps: list[dict[str, Any]]) -> bool:
    nodes = {s["id"] for s in steps if "id" in s}
    indeg = {n: 0 for n in nodes}
    g: dict[str, list[str]] = {n: [] for n in nodes}
    for s in steps:
        for d in s.get("deps", []):
            if d in nodes:
                g[d].append(s["id"])
                indeg[s["id"]] += 1
    q = deque([n for n, deg in indeg.items() if deg == 0])
    cnt = 0
    while q:
        u = q.popleft()
        cnt += 1
        for v in g[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return cnt != len(nodes)


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_protocols(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    mb = float(obj.get("contract", {}).get("max_budget", 1e9))
    req_c = set(obj.get("required_controls", ["positive", "negative"]))
    res = []
    for p in obj.get("protocols", []):
        miss = sorted(req_c - set(p.get("controls", [])))
        steps = p.get("steps", [])
        cyc = _detect_cycle(steps)
        cost = sum(float(s.get("cost", 0.0)) for s in steps)
        res.append({"version": p.get("version", "v?"), "missing_controls": miss, "has_cycle": cyc, "total_cost": round(cost, 2), "valid": not miss and not cyc and cost <= mb})
    return {"case_id": obj.get("case_id", "unknown"), "status": "ok", "protocol_audits": res}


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
    ap = argparse.ArgumentParser(description="l10 expert protocol verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_protocols(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
