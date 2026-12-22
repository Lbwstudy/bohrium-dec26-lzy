"""Functional domain verifier for l04_multistep_data_agent."""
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


def analyze_case(input_dir: pathlib.Path) -> dict[str, Any]:
    case_p = input_dir / "case.json"
    case_data = json.loads(case_p.read_text(encoding="utf-8")) if case_p.exists() else {}
    rows = case_data.get("rows", [])
    docs = case_data.get("documents", [])
    vals = [float(v) for v in case_data.get("values", []) if isinstance(v, (int, float))]
    seen, dups, missing = set(), 0, 0
    for r in rows:
        k = json.dumps(r, sort_keys=True)
        if k in seen:
            dups += 1
        seen.add(k)
        if any(v in (None, "", "NA", "null") for v in r.values()):
            missing += 1
    return {
        "case_id": case_data.get("case_id", ""),
        "status": "ok",
        "domain": "dag_lineage_conservation",
        "row_count": len(rows),
        "duplicate_rows": dups,
        "missing_rows": missing,
        "doc_count": len(docs),
        "value_count": len(vals),
    }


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
        out = analyze_case(pathlib.Path(args.input_dir))
    else:
        out = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
