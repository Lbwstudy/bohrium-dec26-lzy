#!/usr/bin/env python3
"""庐州月 Expert Decision-Tree Lightweight Verifier for l36_discussion_hedge_prevent (challenge-b54a152b)."""
import argparse
import csv
import json
import statistics
from pathlib import Path
from typing import Any

def _extract_docx_text(p: Path) -> list[str]:
    import zipfile, xml.etree.ElementTree as ET
    out = []
    with zipfile.ZipFile(p) as zf:
        if "word/document.xml" in zf.namelist():
            root = ET.fromstring(zf.read("word/document.xml"))
            for para in root.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"):
                txt = "".join(t.text or "" for t in para.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t")).strip()
                if txt:
                    out.append(txt)
    return out

TEMPLATE_PATH = Path(__file__).resolve().parent.parent / "templates" / "output_template.json"


def load_template() -> dict[str, Any]:
    if TEMPLATE_PATH.is_file():
        return json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))
    return {"challenge_id": "challenge-b54a152b", "output_mode": "work_only", "status": "completed"}


def mode_inspect(in_dir: Path) -> dict[str, Any]:
    inventory = []
    if in_dir.is_dir():
        for f in sorted(in_dir.rglob("*")):
            if f.is_file():
                inventory.append({"path": f.relative_to(in_dir).as_posix(), "size": f.stat().st_size})
    cpath = in_dir / "case.json"
    cdata = json.loads(cpath.read_text(encoding="utf-8")) if cpath.is_file() else {}
    return {
        "challenge_id": "challenge-b54a152b",
        "case_id": cdata.get("case_id", "l36_discussion_hedge_prevent-case"),
        "output_mode": "work_only",
        "file_count": len(inventory),
        "inventory": inventory[:40],
        "required_fields": list((cdata.get("output_contract") or {}).get("required_fields", [])),
    }


def mode_analyze(in_dir: Path, out_path: Path, case_json: Path | None = None) -> dict[str, Any]:
    tpl = load_template()
    cpath = case_json if case_json else (in_dir / "case.json")
    cdata = json.loads(cpath.read_text(encoding="utf-8")) if cpath.is_file() else {}
    res = dict(tpl)
    res["case_id"] = cdata.get("case_id", f"l36_discussion_hedge_prevent-case")
    res["challenge_id"] = "challenge-b54a152b"
    res["domain_kind"] = "discussion"
    res["status"] = "completed"

    rows = cdata.get("rows") or cdata.get("records") or []
    if not rows and in_dir.is_dir():
        csvs = sorted(in_dir.rglob("*.csv"))
        if csvs:
            with csvs[0].open("r", encoding="utf-8", errors="replace") as f:
                rows = list(csv.DictReader(f))
    if rows:
        seen, deduped = set(), []
        for r in rows:
            k = json.dumps(r, sort_keys=True, ensure_ascii=False)
            if k not in seen:
                seen.add(k)
                deduped.append(r)
        res["rows_in"] = len(rows)
        res["rows_out"] = len(deduped)

    vals = []
    for v in (cdata.get("values") or []):
        try:
            vals.append(float(v))
        except (TypeError, ValueError):
            pass
    if vals:
        res["numeric_summary"] = {"n": len(vals), "mean": round(statistics.mean(vals), 4), "median": round(statistics.median(vals), 4)}

    if "work_only" == "work_only":
        res["work_only_note"] = "Diagnostics saved to /app/work; final deliverable must be authored directly in /app/output/."

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return res


def mode_check(case_json: Path, result_json: Path) -> dict[str, Any]:
    if not result_json.is_file():
        return {"passed": False, "errors": [f"Missing {result_json}"]}
    res = json.loads(result_json.read_text(encoding="utf-8"))
    errs = []
    if case_json.is_file():
        cdata = json.loads(case_json.read_text(encoding="utf-8"))
        for k in (cdata.get("output_contract") or {}).get("required_fields", []):
            if k not in res:
                errs.append(f"Missing required_field: {k}")
        if cdata.get("case_id") and res.get("case_id") != cdata.get("case_id"):
            errs.append("case_id mismatch")
    return {"passed": len(errs) == 0, "errors": errs}


def main() -> int:
    ap = argparse.ArgumentParser(description="lzy Expert Decision-Tree Verifier (l36_discussion_hedge_prevent)")
    ap.add_argument("--mode", choices=["inspect", "analyze", "check"], required=True)
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--case-json", default=None)
    ap.add_argument("--result-json", default="/app/output/result.json")
    ap.add_argument("--out", default="/app/work/lzy_out.json")
    args = ap.parse_args()

    if args.mode == "inspect":
        out = mode_inspect(Path(args.input_dir))
    elif args.mode == "analyze":
        out = mode_analyze(Path(args.input_dir), Path(args.out), Path(args.case_json) if args.case_json else None)
    else:
        cpath = Path(args.case_json) if args.case_json else Path(args.input_dir) / "case.json"
        out = mode_check(cpath, Path(args.result_json))
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(out))
        return 0 if out["passed"] else 1

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": "ok", "mode": args.mode}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
