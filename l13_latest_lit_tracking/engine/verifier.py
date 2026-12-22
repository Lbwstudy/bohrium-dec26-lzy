"""Functional latest literature tracking verifier: recency window & preprint dedup."""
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


def analyze_tracking(input_dir: pathlib.Path) -> dict[str, Any]:
    case_p = input_dir / "case.json"
    case_data = json.loads(case_p.read_text(encoding="utf-8")) if case_p.exists() else {}
    min_year = int(case_data.get("min_year", 2024))
    kept: dict[str, dict[str, Any]] = {}
    for d in case_data.get("documents", []):
        if int(d.get("year", min_year)) < min_year:
            continue
        k = str(d.get("title", d.get("id", ""))).strip().lower()
        if k not in kept or (not d.get("is_preprint", False) and kept[k].get("is_preprint", False)):
            kept[k] = d
    return {"case_id": case_data.get("case_id", ""), "status": "ok", "tracked_count": len(kept), "items": list(kept.values())}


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
        out = analyze_tracking(pathlib.Path(args.input_dir))
    else:
        out = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
