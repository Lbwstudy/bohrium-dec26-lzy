"""Functional 2-stage literature screening and weighted composite ranking verifier."""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
from typing import Any


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = []
    for p in sorted(input_dir.rglob("*")):
        if p.is_file():
            raw = p.read_bytes()
            files.append({"path": str(p.relative_to(input_dir)), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
    return {"input_dir": str(input_dir), "file_count": len(files), "files": files}


def analyze_screen_rank(input_dir: pathlib.Path) -> dict[str, Any]:
    case_p = input_dir / "case.json"
    case_data = json.loads(case_p.read_text(encoding="utf-8")) if case_p.exists() else {}
    docs = case_data.get("documents", [])
    kept, dropped = [], []
    for d in docs:
        did = str(d.get("id", "UNKNOWN"))
        if d.get("exclude_reason") or d.get("retracted"):
            dropped.append({"id": did, "reason": d.get("exclude_reason") or "retracted"})
            continue
        score = round(0.5 * float(d.get("relevance", 0.5)) + 0.3 * float(d.get("recency", 0.5)) + 0.2 * float(d.get("evidence_tier", 0.5)), 4)
        kept.append({"id": did, "composite_score": score, "year": d.get("year", 0)})
    kept.sort(key=lambda x: (-x["composite_score"], -int(x["year"]), x["id"]))
    return {"case_id": case_data.get("case_id", ""), "status": "ok", "kept": kept, "dropped": dropped}


def check_contract(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
    case_d = json.loads(case_p.read_text(encoding="utf-8"))
    res_d = json.loads(res_p.read_text(encoding="utf-8"))
    errs = []
    if res_d.get("case_id") != case_d.get("case_id"):
        errs.append("case_id mismatch")
    if res_d.get("status") not in {"ok", "partial", "error"}:
        errs.append("invalid status")
    return {"passed": not errs, "errors": errs}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.mode == "inspect":
        out = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        out = analyze_screen_rank(pathlib.Path(args.input_dir))
    else:
        out = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
