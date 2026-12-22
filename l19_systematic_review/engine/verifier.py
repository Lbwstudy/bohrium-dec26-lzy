"""Functional PRISMA 2020 conservation, RoB aggregation, and I^2 heterogeneity verifier."""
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


def analyze_prisma(input_dir: pathlib.Path) -> dict[str, Any]:
    case_p = input_dir / "case.json"
    case_data = json.loads(case_p.read_text(encoding="utf-8")) if case_p.exists() else {}
    flow = case_data.get("prisma_flow", {})
    identified = int(flow.get("records_identified", 0))
    dups = int(flow.get("duplicates_removed", 0))
    screened = int(flow.get("records_screened", 0))
    excl_ta = int(flow.get("excluded_title_abstract", 0))
    full_text = int(flow.get("full_text_assessed", 0))
    reasons = flow.get("full_text_exclusion_reasons", {})
    excl_ft = sum(int(v) for v in reasons.values()) if isinstance(reasons, dict) else int(flow.get("excluded_full_text", 0))
    included = int(flow.get("studies_included", 0))

    gaps = []
    if identified - dups != screened:
        gaps.append(f"identified({identified}) - dups({dups}) != screened({screened})")
    if screened - excl_ta != full_text:
        gaps.append(f"screened({screened}) - excl_ta({excl_ta}) != full_text({full_text})")
    if full_text - excl_ft != included:
        gaps.append(f"full_text({full_text}) - excl_ft({excl_ft}) != included({included})")

    rob = {"low": 0, "some_concerns": 0, "high": 0}
    for s in case_data.get("studies", []):
        k = str(s.get("rob", "some_concerns")).lower()
        if k in rob:
            rob[k] += 1

    i2 = case_data.get("i2_percent")
    het = "unknown" if i2 is None else ("low" if float(i2) < 25 else "moderate" if float(i2) < 50 else "substantial" if float(i2) <= 75 else "considerable")
    return {
        "case_id": case_data.get("case_id", ""),
        "status": "ok",
        "prisma_conserved": len(gaps) == 0,
        "discrepancies": gaps,
        "rob_summary": rob,
        "i2_percent": i2,
        "heterogeneity_grade": het,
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
        out = analyze_prisma(pathlib.Path(args.input_dir))
    else:
        out = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if out.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
