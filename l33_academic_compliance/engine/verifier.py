"""Functional academic compliance verifier: IRB, COPE/ICMJE, COI, and data availability."""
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


def analyze_compliance(input_dir: pathlib.Path) -> dict[str, Any]:
    case_p = input_dir / "case.json"
    case_data = json.loads(case_p.read_text(encoding="utf-8")) if case_p.exists() else {}
    gaps = [k for k in ("irb_approved", "coi_disclosed", "icmje_met", "data_available") if case_data.get(k) is False]
    if case_data.get("plagiarism_flag") or case_data.get("image_manipulation_flag"):
        verdict = "major_ethics_blocker"
    elif gaps:
        verdict = "minor_disclosure_gap"
    else:
        verdict = "compliant"
    return {"case_id": case_data.get("case_id", ""), "status": "ok", "gaps": gaps, "verdict": verdict}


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
        out = analyze_compliance(pathlib.Path(args.input_dir))
    else:
        out = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
