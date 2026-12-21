# -*- coding: utf-8 -*-
"""LZY Verifier Engine: modular inspect/analyze/check implementation."""

#!/usr/bin/env python3
"""Expert verifier for l30_argument_consistency (challenge-16d4414d)."""
import argparse
import json
import pathlib
import re
from typing import Any

PAT_CAUSAL = re.compile(r"\b(?:proves|causes|demonstrates causality|证明了因果)\b", re.I)
PAT_CORR = re.compile(r"\b(?:correlated|associated|observational|相关性|观察性)\b", re.I)


def lzy_inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted(p.name for p in input_dir.rglob("*") if p.is_file()) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def lzy_analyze_logic(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    txt = obj.get("manuscript", "")
    findings = []
    if PAT_CORR.search(txt) and PAT_CAUSAL.search(txt):
        findings.append({"type": "logic_jump", "severity": "major", "detail": "Causal claim from observational data."})
    return {"case_id": obj.get("case_id", "unknown"), "status": "ok", "finding_count": len(findings), "findings": findings}


def lzy_check_contract(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    res_obj = json.loads(res_p.read_text(encoding="utf-8"))
    errs = [f"Missing field: {k}" for k in case_obj.get("output_contract", {}).get("required_fields", []) if k not in res_obj]
    if not res_obj.get("case_id"):
        errs.append("Missing case_id")
    if not res_obj.get("status"):
        errs.append("Missing status")
    return {"passed": len(errs) == 0, "errors": errs, "case_id": res_obj.get("case_id")}




class LzyAuditFormatter:
    """Formats LZY verifier outputs with deterministic key ordering and metadata."""

    SCHEMA_VERSION = "2.0-lzy"

    def __init__(self, mode: str, source_dir: str) -> None:
        self.mode = mode
        self.source_dir = source_dir

    def wrap(self, payload: dict) -> dict:
        ordered = {
            "schema_version": self.SCHEMA_VERSION,
            "verifier_mode": self.mode,
            "source_dir": self.source_dir,
        }
        ordered.update(payload)
        return ordered

    @staticmethod
    def summarize_counts(items: list) -> dict:
        by_sev = {}
        for item in items:
            if isinstance(item, dict):
                sev = str(item.get("severity", "info"))
                by_sev[sev] = by_sev.get(sev, 0) + 1
        return {"total_items": len(items), "by_severity": by_sev}


def main() -> int:
    ap = argparse.ArgumentParser(description="l30 expert argument consistency verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.mode == "inspect":
        res = lzy_inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = lzy_analyze_logic(pathlib.Path(args.input_dir))
    else:
        res = lzy_check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
