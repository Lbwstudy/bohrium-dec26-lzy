#!/usr/bin/env python3
"""Expert statistical verifier for l02_stat_analysis (challenge-c0e1e220)."""
import argparse
import csv
import json
import math
import pathlib
import sqlite3
from typing import Any

import numpy as np


def _cohens_d(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = len(a), len(b)
    if na < 2 or nb < 2:
        return 0.0
    va, vb = np.var(a, ddof=1), np.var(b, ddof=1)
    sp = math.sqrt(((na - 1) * va + (nb - 1) * vb) / max(1, na + nb - 2))
    return float((np.mean(a) - np.mean(b)) / sp) if sp > 0 else 0.0


def _welch_t(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    na, nb = len(a), len(b)
    if na < 2 or nb < 2:
        return (0.0, 1.0)
    va, vb = float(np.var(a, ddof=1)), float(np.var(b, ddof=1))
    se = math.sqrt(va / na + vb / nb)
    if se == 0:
        return (0.0, 1.0)
    t_stat = (float(np.mean(a)) - float(np.mean(b))) / se
    try:
        from scipy import stats
        _, p_val = stats.ttest_ind(a, b, equal_var=False)
        return (float(t_stat), float(p_val))
    except Exception:
        # Normal approximation fallback when scipy is unavailable
        z = abs(t_stat)
        p_approx = math.erfc(z / math.sqrt(2.0))
        return (float(t_stat), float(p_approx))


def _desc(arr: np.ndarray) -> dict[str, float]:
    q25, med, q75 = np.percentile(arr, [25, 50, 75])
    return {
        "n": int(len(arr)),
        "mean": round(float(np.mean(arr)), 4),
        "sd": round(float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0, 4),
        "median": round(float(med), 4),
        "iqr": round(float(q75 - q25), 4),
    }


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_stats(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    groups: dict[str, list[float]] = {}

    dbs = sorted(list(input_dir.rglob("*.db")) + list(input_dir.rglob("*.sqlite")))
    csvs = sorted(input_dir.rglob("*.csv"))

    if dbs:
        with sqlite3.connect(dbs[0]) as conn:
            tbls = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
            if tbls:
                rows = conn.execute(f"SELECT * FROM {tbls[0]}").fetchall()
                for r in rows:
                    if len(r) >= 2:
                        try:
                            groups.setdefault(str(r[0]), []).append(float(r[1]))
                        except (TypeError, ValueError):
                            pass
    elif csvs:
        with csvs[0].open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
            for row in csv.DictReader(fh):
                vals = list(row.values())
                if len(vals) >= 2:
                    try:
                        groups.setdefault(str(vals[0]), []).append(float(vals[1]))
                    except (TypeError, ValueError):
                        pass

    if not groups and case_obj.get("values"):
        vals = [float(x) for x in case_obj["values"] if isinstance(x, (int, float))]
        groups["all"] = vals

    desc_map = {k: _desc(np.asarray(v, dtype=float)) for k, v in groups.items() if v}
    comparison = {}
    keys = list(desc_map.keys())
    if len(keys) >= 2:
        a = np.asarray(groups[keys[0]], dtype=float)
        b = np.asarray(groups[keys[1]], dtype=float)
        t_val, p_val = _welch_t(a, b)
        d_val = _cohens_d(a, b)
        se_diff = math.sqrt(np.var(a, ddof=1) / len(a) + np.var(b, ddof=1) / len(b)) if len(a) > 1 and len(b) > 1 else 0.0
        diff = float(np.mean(a) - np.mean(b))
        comparison = {
            "groups": [keys[0], keys[1]],
            "welch_t": round(t_val, 4),
            "p_value": round(p_val, 6),
            "cohens_d": round(d_val, 4),
            "diff_ci_95": [round(diff - 1.96 * se_diff, 4), round(diff + 1.96 * se_diff, 4)],
        }

    return {
        "case_id": case_obj.get("case_id", "unknown"),
        "status": "ok",
        "descriptives": desc_map,
        "comparison": comparison,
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
    ap = argparse.ArgumentParser(description="l02 expert statistical verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_stats(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
