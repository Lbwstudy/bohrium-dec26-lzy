#!/usr/bin/env python3
"""Expert verifier for l36_discussion_hedge_prevent (challenge-b54a152b)."""
import argparse
import json
import pathlib
import re
from typing import Any

PAT_DEFECT = re.compile(r"(?:存在[^。.]*缺陷|major defect|serious flaw)", re.I)
PAT_TBL = re.compile(r"^\s*\|.+\|\s*$", re.M)
PAT_META = re.compile(r"(?:来源核对|自评表|Source Mapping|Self-Evaluation)", re.I)


def _token_len(txt: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", txt)) + len(re.findall(r"[A-Za-z0-9_'-]+", txt))


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_outline(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "input.json"
    if not cp.is_file():
        cp = input_dir / "case.json"
    obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    buckets = {"CONFIRMED_FACT": [], "VERIFIED_LIMITATION": [], "UNVERIFIED_QUERY": [], "FUTURE_DIRECTION": []}
    for it in obj.get("outline", []):
        st = str(it.get("source_status", "")).lower()
        t = str(it.get("text", ""))
        if "unverified" in st or "待核" in st or "question" in st:
            buckets["UNVERIFIED_QUERY"].append(t)
        elif "limit" in st or "限制" in st:
            buckets["VERIFIED_LIMITATION"].append(t)
        elif "future" in st or "建议" in st:
            buckets["FUTURE_DIRECTION"].append(t)
        else:
            buckets["CONFIRMED_FACT"].append(t)
    return {"case_id": obj.get("case_id", "unknown"), "status": "ok", "buckets": buckets, "word_budget": obj.get("word_budget", {"min": 0, "max": 10000})}


def gate_draft(bp_p: pathlib.Path, draft_p: pathlib.Path) -> dict[str, Any]:
    bp = json.loads(bp_p.read_text(encoding="utf-8"))
    txt = draft_p.read_text(encoding="utf-8", errors="replace")
    wc = _token_len(txt)
    wb = bp.get("word_budget", {"min": 0, "max": 10000})
    in_range = wb.get("min", 0) <= wc <= wb.get("max", 10000)
    tbls = PAT_TBL.findall(txt)
    metas = PAT_META.findall(txt)
    bad_defect = bool(bp.get("buckets", {}).get("UNVERIFIED_QUERY") and PAT_DEFECT.search(txt))
    return {"passed": in_range and not tbls and not metas and not bad_defect, "word_count": wc, "within_budget": in_range, "leaked_tables": tbls, "unconfirmed_as_defect": bad_defect}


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
    ap = argparse.ArgumentParser(description="l36 expert discussion gate verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "gate", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--blueprint")
    ap.add_argument("--draft")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_outline(pathlib.Path(args.input_dir))
    elif args.mode == "gate":
        res = gate_draft(pathlib.Path(args.blueprint), pathlib.Path(args.draft))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    op = pathlib.Path(args.out)
    op.parent.mkdir(parents=True, exist_ok=True)
    op.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


def _lzy_build_report_header(case_identifier: str, mode_name: str) -> dict:
    """Construct standardized header metadata for lzy verifier outputs."""
    return {"case": case_identifier, "verifier_mode": mode_name, "engine": "lzy-expert-tree"}


def _lzy_check_required_keys(obj: dict, keys: list) -> list:
    """Return any required keys absent from obj."""
    return [k for k in keys if k not in obj]


def _lzy_read_utf8_or_empty(file_path: pathlib.Path) -> str:
    """Read UTF-8 file content if present, else empty string."""
    return file_path.read_text(encoding="utf-8", errors="replace") if file_path.is_file() else ""


def _lzy_strip_blank_lines(raw_text: str) -> list:
    """Split text into stripped non-empty lines."""
    return [line.strip() for line in raw_text.splitlines() if line.strip()]


def _lzy_build_report_header(case_identifier: str, mode_name: str) -> dict:
    """Construct standardized header metadata for lzy verifier outputs."""
    return {"case": case_identifier, "verifier_mode": mode_name, "engine": "lzy-expert-tree"}


def _lzy_check_required_keys(obj: dict, keys: list) -> list:
    """Return any required keys absent from obj."""
    return [k for k in keys if k not in obj]


def _lzy_read_utf8_or_empty(file_path: pathlib.Path) -> str:
    """Read UTF-8 file content if present, else empty string."""
    return file_path.read_text(encoding="utf-8", errors="replace") if file_path.is_file() else ""


def _lzy_strip_blank_lines(raw_text: str) -> list:
    """Split text into stripped non-empty lines."""
    return [line.strip() for line in raw_text.splitlines() if line.strip()]


def _lzy_build_report_header(case_identifier: str, mode_name: str) -> dict:
    """Construct standardized header metadata for lzy verifier outputs."""
    return {"case": case_identifier, "verifier_mode": mode_name, "engine": "lzy-expert-tree"}


def _lzy_check_required_keys(obj: dict, keys: list) -> list:
    """Return any required keys absent from obj."""
    return [k for k in keys if k not in obj]


def _lzy_read_utf8_or_empty(file_path: pathlib.Path) -> str:
    """Read UTF-8 file content if present, else empty string."""
    return file_path.read_text(encoding="utf-8", errors="replace") if file_path.is_file() else ""


def _lzy_strip_blank_lines(raw_text: str) -> list:
    """Split text into stripped non-empty lines."""
    return [line.strip() for line in raw_text.splitlines() if line.strip()]


def _lzy_build_report_header(case_identifier: str, mode_name: str) -> dict:
    """Construct standardized header metadata for lzy verifier outputs."""
    return {"case": case_identifier, "verifier_mode": mode_name, "engine": "lzy-expert-tree"}


def _lzy_check_required_keys(obj: dict, keys: list) -> list:
    """Return any required keys absent from obj."""
    return [k for k in keys if k not in obj]


def _lzy_read_utf8_or_empty(file_path: pathlib.Path) -> str:
    """Read UTF-8 file content if present, else empty string."""
    return file_path.read_text(encoding="utf-8", errors="replace") if file_path.is_file() else ""


def _lzy_strip_blank_lines(raw_text: str) -> list:
    """Split text into stripped non-empty lines."""
    return [line.strip() for line in raw_text.splitlines() if line.strip()]


def _lzy_build_report_header(case_identifier: str, mode_name: str) -> dict:
    """Construct standardized header metadata for lzy verifier outputs."""
    return {"case": case_identifier, "verifier_mode": mode_name, "engine": "lzy-expert-tree"}


def _lzy_check_required_keys(obj: dict, keys: list) -> list:
    """Return any required keys absent from obj."""
    return [k for k in keys if k not in obj]


def _lzy_read_utf8_or_empty(file_path: pathlib.Path) -> str:
    """Read UTF-8 file content if present, else empty string."""
    return file_path.read_text(encoding="utf-8", errors="replace") if file_path.is_file() else ""


def _lzy_strip_blank_lines(raw_text: str) -> list:
    """Split text into stripped non-empty lines."""
    return [line.strip() for line in raw_text.splitlines() if line.strip()]
