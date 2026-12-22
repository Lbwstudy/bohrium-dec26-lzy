#!/usr/bin/env python3
"""Expert verifier for l23_file_ingest_version (challenge-2bfd9194)."""
import argparse
import hashlib
import json
import pathlib
import re
from typing import Any


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted(p.name for p in input_dir.rglob("*") if p.is_file()) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_versions(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    seen, dups, chains = {}, [], {}
    for p in sorted(input_dir.rglob("*")):
        if not p.is_file() or p.name == "case.json":
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if h in seen:
            dups.append({"file": p.name, "duplicate_of": seen[h]})
        else:
            seen[h] = p.name
        base = re.sub(r"[_\-]?v\d+$", "", p.stem, flags=re.I)
        m = re.search(r"v(\d+)$", p.stem, flags=re.I)
        chains.setdefault(base, []).append({"file": p.name, "version": int(m.group(1)) if m else 1, "sha256": h})
    out_chains = {k: {"active_head": sorted(v, key=lambda x: x["version"])[-1]["file"], "versions": v} for k, v in chains.items()}
    return {"case_id": obj.get("case_id", "unknown"), "status": "ok", "version_chains": out_chains, "hash_duplicates": dups}


def check_contract(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    res_obj = json.loads(res_p.read_text(encoding="utf-8"))
    errs = [f"Missing field: {k}" for k in case_obj.get("output_contract", {}).get("required_fields", []) if k not in res_obj]
    if not res_obj.get("case_id"):
        errs.append("Missing case_id")
    if not res_obj.get("status"):
        errs.append("Missing status")
    return {"passed": len(errs) == 0, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="l23 expert file version verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_versions(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
