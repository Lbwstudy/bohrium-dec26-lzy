#!/usr/bin/env python3
"""Expert verifier for l18_multidoc_compare (challenge-95061011)."""
import argparse
import csv
import json
from pathlib import Path
from typing import Any

SHARED_DIMS = (
    "paper_id", "question", "dataset", "split", "method",
    "metric", "units", "material", "pollutant", "budget",
    "value", "findings", "limitations",
)
COMP_AXES = ("dataset", "split", "units", "material", "pollutant", "budget", "protocol")


def inspect_workspace(input_dir: Path) -> dict[str, Any]:
    files = sorted(p.relative_to(input_dir).as_posix() for p in input_dir.rglob("*") if p.is_file()) if input_dir.exists() else []
    return {"challenge_id": "challenge-95061011", "input_dir": str(input_dir), "files": files, "total": len(files)}


def _load_documents(input_dir: Path) -> tuple[str, list[dict[str, Any]]]:
    case_id = "l18-case"
    docs: list[dict[str, Any]] = []
    for name in ("comparison-workorder.json", "case.json", "input.json"):
        cp = input_dir / name
        if cp.is_file():
            obj = json.loads(cp.read_text(encoding="utf-8"))
            case_id = obj.get("case_id", case_id)
            for d in obj.get("documents", obj.get("papers", [])):
                if isinstance(d, dict):
                    docs.append(d)
    for jp in sorted(input_dir.rglob("*.json")):
        if jp.name in ("comparison-workorder.json", "case.json", "input.json"):
            continue
        try:
            obj = json.loads(jp.read_text(encoding="utf-8"))
            if isinstance(obj, dict) and any(k in obj for k in ("paper_id", "method", "metric", "findings")):
                docs.append(obj)
            elif isinstance(obj, list):
                docs.extend(x for x in obj if isinstance(x, dict))
        except Exception:
            pass
    for cp in sorted(input_dir.rglob("*.csv")):
        try:
            with cp.open("r", encoding="utf-8", errors="replace") as fh:
                for row in csv.DictReader(fh):
                    docs.append(dict(row))
        except Exception:
            pass
    return case_id, docs


def analyze_compare(input_dir: Path, out_dir: Path | None = None) -> dict[str, Any]:
    case_id, docs = _load_documents(input_dir)
    matrix: list[dict[str, Any]] = []
    for idx, d in enumerate(docs, 1):
        row = {"paper_id": str(d.get("paper_id") or d.get("id") or f"P{idx}")}
        for dim in SHARED_DIMS[1:]:
            val = d.get(dim)
            row[dim] = val if (val not in (None, "", [])) else "not_reported"
        row["protocol"] = d.get("protocol") or "not_reported"
        matrix.append(row)

    incompatibilities: list[dict[str, Any]] = []
    mismatch_axes: list[str] = []
    if len(matrix) >= 2:
        for ax in COMP_AXES:
            vals = {str(r.get(ax, "not_reported")).strip() for r in matrix if r.get(ax) != "not_reported"}
            if len(vals) > 1:
                mismatch_axes.append(ax)
                incompatibilities.append({
                    "axis": ax,
                    "distinct_values": sorted(vals),
                    "reason": f"Papers differ on {ax}; direct head-to-head ranking is invalid.",
                })

    agreements: list[dict[str, Any]] = []
    contradictions: list[dict[str, Any]] = []
    if len(matrix) >= 2:
        by_metric: dict[str, list[dict[str, Any]]] = {}
        for r in matrix:
            m = str(r.get("metric", "not_reported"))
            if m != "not_reported":
                by_metric.setdefault(m, []).append(r)
        for m, grp in by_metric.items():
            if len(grp) >= 2:
                vals = [str(g.get("value", "not_reported")) for g in grp]
                pids = [g["paper_id"] for g in grp]
                if len(set(vals)) == 1 and vals[0] != "not_reported":
                    agreements.append({"metric": m, "paper_ids": pids, "value": vals[0]})
                else:
                    contradictions.append({
                        "metric": m,
                        "paper_ids": pids,
                        "values": vals,
                        "attributed_cause": f"Mismatch on axes: {mismatch_axes}" if mismatch_axes else "Method or experimental variance",
                    })

    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        lines = [f"# Multi-Document Comparison Report ({case_id})", "", "## Comparison Matrix", ""]
        lines.append("| " + " | ".join(SHARED_DIMS) + " |")
        lines.append("| " + " | ".join(["---"] * len(SHARED_DIMS)) + " |")
        for r in matrix:
            lines.append("| " + " | ".join(str(r.get(d, "not_reported")) for d in SHARED_DIMS) + " |")
        (out_dir / "comparison_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    return {
        "case_id": case_id,
        "status": "completed" if matrix else "insufficient_evidence",
        "comparable": len(mismatch_axes) == 0 and len(matrix) >= 2,
        "mismatch_axes": mismatch_axes,
        "comparison_matrix": matrix,
        "metric_incomparabilities": incompatibilities,
        "agreements": agreements,
        "contradictions_or_spread": contradictions,
    }


def check_contract(case_p: Path, res_p: Path) -> dict[str, Any]:
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    res_obj = json.loads(res_p.read_text(encoding="utf-8"))
    errs = [f"Missing field: {k}" for k in case_obj.get("output_contract", {}).get("required_fields", []) if k not in res_obj]
    if not res_obj.get("case_id"):
        errs.append("Missing case_id")
    if not res_obj.get("status"):
        errs.append("Missing status")
    return {"passed": len(errs) == 0, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="l18 expert multidoc compare verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    op = Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    if args.mode == "inspect":
        res = inspect_workspace(Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_compare(Path(args.input_dir), op.parent)
    else:
        res = check_contract(Path(args.case_json), Path(args.result_json))
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
