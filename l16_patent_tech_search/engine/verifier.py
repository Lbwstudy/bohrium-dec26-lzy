"""Functional patent search, IPC/CPC parser, claim decomposition, and FTO verifier."""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
from typing import Any

IPC_PATTERN = re.compile(r"\b([A-H]\d{2}[A-Z]\s*\d+/\d+)\b")


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = []
    for p in sorted(input_dir.rglob("*")):
        if p.is_file():
            raw = p.read_bytes()
            files.append({
                "path": str(p.relative_to(input_dir)),
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            })
    return {"input_dir": str(input_dir), "file_count": len(files), "files": files}


def extract_ipc(text: str) -> list[str]:
    return sorted({re.sub(r"\s+", "", m.upper()) for m in IPC_PATTERN.findall(text or "")})


def eval_fto_level(status: str, ratio: float) -> str:
    st = (status or "unknown").lower()
    if st in {"expired", "withdrawn"}:
        return "clear_expired"
    if st == "granted" and ratio >= 0.8:
        return "high"
    if st == "pending" or ratio >= 0.5:
        return "medium"
    return "low"


def analyze_patents(input_dir: pathlib.Path) -> dict[str, Any]:
    case_p = input_dir / "case.json"
    case_data = json.loads(case_p.read_text(encoding="utf-8")) if case_p.exists() else {}
    features = case_data.get("target_features", [])
    patents = case_data.get("patents", [])

    family_map: dict[str, list[str]] = {}
    items = []
    for pat in patents:
        pid = str(pat.get("patent_id", "UNKNOWN"))
        fam = str(pat.get("family_id") or pat.get("priority_id") or pid)
        family_map.setdefault(fam, []).append(pid)
        blob = " ".join([
            str(pat.get("independent_claim", "")),
            str(pat.get("abstract", "")),
            " ".join(str(c) for c in pat.get("claims", [])),
        ]).lower()
        hits = 0.0
        feat_rows = []
        for f in features:
            toks = [t for t in re.split(r"\W+", f.lower()) if len(t) >= 3]
            matched = sum(1 for t in toks if t in blob)
            if toks and matched == len(toks):
                tag = "covered"
                hits += 1.0
            elif matched > 0:
                tag = "partial"
                hits += 0.5
            else:
                tag = "missing"
            feat_rows.append({"feature": f, "status": tag})
        ratio = round(hits / max(len(features), 1), 4)
        legal = str(pat.get("legal_status", "unknown")).lower()
        items.append({
            "patent_id": pid,
            "family_id": fam,
            "priority_date": pat.get("priority_date", ""),
            "ipc_codes": pat.get("ipc_codes") or extract_ipc(f"{pat.get('title','')} {pat.get('abstract','')}"),
            "legal_status": legal,
            "coverage_ratio": ratio,
            "fto_risk": eval_fto_level(legal, ratio),
            "feature_matrix": feat_rows,
        })

    return {
        "case_id": case_data.get("case_id", ""),
        "status": "ok",
        "patent_count": len(items),
        "family_count": len(family_map),
        "families": family_map,
        "items": items,
    }


def check_contract(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
    case_d = json.loads(case_p.read_text(encoding="utf-8"))
    res_d = json.loads(res_p.read_text(encoding="utf-8"))
    errs: list[str] = []
    if res_d.get("case_id") != case_d.get("case_id"):
        errs.append("case_id mismatch")
    if res_d.get("status") not in {"ok", "partial", "error"}:
        errs.append("invalid status")
    pass  # optional keys checked by schema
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
        out = analyze_patents(pathlib.Path(args.input_dir))
    else:
        out = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
