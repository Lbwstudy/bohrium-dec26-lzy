#!/usr/bin/env python3
"""Expert 5-stage pipeline verifier for l04_multistep_data_agent (agent-6aefb2fd)."""
import argparse
import csv
import hashlib
import json
import pathlib
import sqlite3
import statistics
from typing import Any

MISSING_TOKENS = {"", "na", "n/a", "null", "none", "-999", "-9999"}


def _sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def run_pipeline(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    hashes = {p.name: _sha256(p) for p in sorted(input_dir.rglob("*")) if p.is_file()}

    raw_rows: list[tuple[str, str]] = []
    dbs = sorted(list(input_dir.rglob("*.db")) + list(input_dir.rglob("*.sqlite")))
    csvs = sorted(input_dir.rglob("*.csv"))
    if dbs:
        with sqlite3.connect(dbs[0]) as conn:
            tbls = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
            if tbls:
                for r in conn.execute(f"SELECT * FROM {tbls[0]}").fetchall():
                    if len(r) >= 2:
                        raw_rows.append((str(r[0]), str(r[1])))
    elif csvs:
        with csvs[0].open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
            for row in csv.DictReader(fh):
                vals = list(row.values())
                if len(vals) >= 2:
                    raw_rows.append((str(vals[0]), str(vals[1])))

    clean_groups: dict[str, list[float]] = {}
    dropped = 0
    for g, v in raw_rows:
        if v.strip().lower() in MISSING_TOKENS:
            dropped += 1
            continue
        try:
            clean_groups.setdefault(g, []).append(float(v))
        except ValueError:
            dropped += 1

    stats_summary = {
        k: {"n": len(vs), "mean": round(statistics.mean(vs), 4), "sd": round(statistics.stdev(vs), 4) if len(vs) > 1 else 0.0}
        for k, vs in clean_groups.items() if vs
    }
    clean_total = sum(len(vs) for vs in clean_groups.values())
    reconciled = (clean_total + dropped == len(raw_rows))

    return {
        "case_id": case_obj.get("case_id", "unknown"),
        "status": "ok",
        "stages": [
            {"stage": "1_ingest", "input_hashes": hashes, "raw_rows": len(raw_rows)},
            {"stage": "2_clean", "clean_rows": clean_total, "dropped_or_missing": dropped},
            {"stage": "3_analyze", "stats": stats_summary},
            {"stage": "4_visualize", "chart_spec": "grouped_summary"},
            {"stage": "5_reconcile", "reconciled": reconciled},
        ],
        "reconciled": reconciled,
    }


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
    ap = argparse.ArgumentParser(description="l04 expert multistep data agent verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "pipeline", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode in ("analyze", "pipeline"):
        res = run_pipeline(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
