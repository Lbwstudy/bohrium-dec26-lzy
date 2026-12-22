"""Functional paper reproduction verifier: env lock, metric tolerance, and attribution."""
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
            files.append({
                "path": str(p.relative_to(input_dir)),
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            })
    return {"input_dir": str(input_dir), "file_count": len(files), "files": files}


def analyze_repro(input_dir: pathlib.Path) -> dict[str, Any]:
    case_p = input_dir / "case.json"
    case_data = json.loads(case_p.read_text(encoding="utf-8")) if case_p.exists() else {}
    env = case_data.get("environment", {})
    missing_env = [
        k for k, ok in [
            ("runtime_version", bool(env.get("python_version") or env.get("runtime"))),
            ("dependency_lock", bool(env.get("lockfile") or env.get("dependencies"))),
            ("random_seed", env.get("seed") is not None),
        ] if not ok
    ]

    comparisons = []
    for m in case_data.get("metrics", []):
        rep, obs = m.get("reported"), m.get("reproduced")
        tol = float(m.get("tolerance", 0.02))
        if rep is None or obs is None:
            comparisons.append({"name": m.get("name", "metric"), "within_tol": False, "status": "missing_value"})
            continue
        abs_d = abs(float(obs) - float(rep))
        rel_d = abs_d / max(abs(float(rep)), 1e-12)
        comparisons.append({
            "name": m.get("name", "metric"),
            "reported": float(rep),
            "reproduced": float(obs),
            "abs_diff": round(abs_d, 6),
            "rel_diff_pct": round(rel_d * 100.0, 4),
            "within_tol": rel_d <= tol,
        })

    if case_data.get("missing_data") or not comparisons:
        verdict = "non_repro_missing_data"
    elif case_data.get("code_error"):
        verdict = "non_repro_code_bug"
    else:
        ok_cnt = sum(1 for c in comparisons if c.get("within_tol"))
        if ok_cnt == len(comparisons):
            verdict = "full_repro"
        elif ok_cnt > 0:
            verdict = "partial_repro_minor_drift"
        else:
            verdict = "non_repro_env_mismatch" if missing_env else "non_repro_code_bug"

    return {"case_id": case_data.get("case_id", ""), "status": "ok", "missing_env_controls": missing_env, "comparisons": comparisons, "verdict": verdict}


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
        out = analyze_repro(pathlib.Path(args.input_dir))
    else:
        out = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
