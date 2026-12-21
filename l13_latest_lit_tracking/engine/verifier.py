#!/usr/bin/env python3
"""Functional incremental literature tracker & verifier for l13_latest_lit_tracking (challenge-1e85736f)."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any


def canonical_record_id(rec: dict[str, Any]) -> str:
    doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", str(rec.get("doi") or "").strip().lower())
    if doi:
        return f"doi:{doi}"
    ax = re.sub(r"v\d+$", "", str(rec.get("arxiv_id") or rec.get("arxiv") or "").strip().lower())
    if ax:
        return f"arxiv:{ax}"
    if rec.get("id"):
        return f"id:{str(rec['id']).strip()}"
    return f"title:{re.sub(r'[^a-z0-9]+', '', str(rec.get('title') or '').lower())}"


def inspect_snapshot(input_dir: Path) -> dict[str, Any]:
    files = sorted(p.relative_to(input_dir).as_posix() for p in input_dir.rglob("*") if p.is_file()) if input_dir.exists() else []
    return {"challenge_id": "challenge-1e85736f", "mode": "inspect", "files": files, "total": len(files)}


def analyze_incremental(input_dir: Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    if not cp.is_file():
        cp = input_dir / "input.json"
    obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    prev_recs = obj.get("previous_snapshot") or obj.get("prior_state") or []
    curr_recs = obj.get("current_snapshot") or obj.get("new_batch") or []
    if not prev_recs and (input_dir / "previous_snapshot.json").is_file():
        prev_recs = json.loads((input_dir / "previous_snapshot.json").read_text(encoding="utf-8"))
    if not curr_recs and (input_dir / "current_snapshot.json").is_file():
        curr_recs = json.loads((input_dir / "current_snapshot.json").read_text(encoding="utf-8"))

    prev_idx = {canonical_record_id(r): r for r in prev_recs if isinstance(r, dict)}
    win = obj.get("window") or {}
    ws = str(win.get("start") or "")
    we = str(win.get("end") or "")

    new_l, upd_l, dup_l, ret_l, bf_l = [], [], [], [], []
    seen: set[str] = set()
    for r in curr_recs:
        if not isinstance(r, dict):
            continue
        k = canonical_record_id(r)
        if k in seen:
            dup_l.append({"key": k, "reason": "duplicate_in_batch", "record": r})
            continue
        seen.add(k)
        st = str(r.get("status") or r.get("notice") or "").lower()
        if any(w in st for w in ("retract", "erratum", "correction", "withdrawn")):
            ret_l.append({"key": k, "status": st, "record": r})
        pd, idd = str(r.get("published_date") or ""), str(r.get("indexed_date") or "")
        if ws and pd and idd and pd < ws <= idd:
            bf_l.append({"key": k, "published_date": pd, "indexed_date": idd})
        if k not in prev_idx:
            new_l.append(r)
        elif prev_idx[k] != r:
            upd_l.append({"key": k, "record": r})
        else:
            dup_l.append({"key": k, "reason": "unchanged_prior", "record": r})

    rhash = hashlib.sha256(json.dumps({"n": [canonical_record_id(x) for x in new_l], "u": [x["key"] for x in upd_l]}, sort_keys=True).encode("utf-8")).hexdigest()
    return {
        "case_id": obj.get("case_id", "l13-case"),
        "status": "completed",
        "new_items": new_l,
        "updated_items": upd_l,
        "suppressed_duplicates": dup_l,
        "retractions_or_corrections": ret_l,
        "window_audit": {"window_start": ws, "window_end": we, "delayed_indexing_backfills": bf_l, "idempotent_replay_hash": rhash},
    }


def check_contract(case_p: Path, res_p: Path) -> dict[str, Any]:
    cobj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    robj = json.loads(res_p.read_text(encoding="utf-8"))
    errs = [f"Missing field: {k}" for k in cobj.get("output_contract", {}).get("required_fields", []) if k not in robj]
    if not robj.get("case_id"):
        errs.append("Missing case_id")
    if not robj.get("status"):
        errs.append("Missing status")
    return {"passed": len(errs) == 0, "errors": errs, "case_id": robj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="l13 incremental literature verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    op = Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    if args.mode == "inspect":
        res = inspect_snapshot(Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_incremental(Path(args.input_dir))
    else:
        res = check_contract(Path(args.case_json), Path(args.result_json))
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
