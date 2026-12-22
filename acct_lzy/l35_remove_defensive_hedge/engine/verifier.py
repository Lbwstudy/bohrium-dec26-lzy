#!/usr/bin/env python3
"""Expert verifier for l35_remove_defensive_hedge (challenge-44dab433)."""
import argparse
import json
import pathlib
import re
from typing import Any

PAT_STRAW = re.compile(r"(?:所有情况|普遍适用|all contexts|universally)", re.I)
PAT_CONF = re.compile(r"(?:未测量的|潜在干扰|unmeasured|unknown confounder)", re.I)
PAT_EMPTY = re.compile(r"(?:继续存疑|极度谨慎|extreme caution|must be interpreted with caution)", re.I)
PAT_BOUND = re.compile(r"(?:非随机|观察性|单中心|non-randomized|observational|single-center)", re.I)
PAT_NULL = re.compile(r"(?:阴性结果|无显著差异|no significant difference|did not differ)", re.I)
PAT_NUM = re.compile(r"(?<![A-Za-z0-9_])\d+(?:\.\d+)?%?")


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_draft(input_dir: pathlib.Path) -> dict[str, Any]:
    case_p = input_dir / "case.json"
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    draft = case_obj.get("draft", "")
    record = case_obj.get("research_record", "")
    locked = case_obj.get("locked_spans", [])
    sents = [s.strip() for s in re.split(r"(?<=[。！？.!?])\s*", draft.strip()) if s.strip()]
    items = []
    for s in sents:
        if any(sp and sp in s for sp in locked):
            lbl = "LOCKED_SPAN"
        elif PAT_BOUND.search(s):
            lbl = "PROTECTED_DESIGN_BOUND"
        elif PAT_NULL.search(s):
            lbl = "PROTECTED_NULL_RESULT"
        elif PAT_STRAW.search(s):
            lbl = "REDUNDANT_STRAWMAN"
        elif PAT_CONF.search(s) and not any(k in record for k in ("confounder", "干扰")):
            lbl = "UNFOUNDED_CONFOUNDER"
        elif PAT_EMPTY.search(s):
            lbl = "EMPTY_CAVEAT_STACK"
        else:
            lbl = "NORMAL_PROSE"
        items.append({"sentence": s, "label": lbl})
    return {
        "case_id": case_obj.get("case_id", "unknown"),
        "status": "ok",
        "items": items,
        "locked_spans": locked,
        "numbers": sorted(set(PAT_NUM.findall(draft))),
    }


def diff_check(plan_p: pathlib.Path, rev_p: pathlib.Path) -> dict[str, Any]:
    plan = json.loads(plan_p.read_text(encoding="utf-8"))
    rev = rev_p.read_text(encoding="utf-8", errors="replace")
    bad_locks = [sp for sp in plan.get("locked_spans", []) if sp and sp not in rev]
    rev_nums = set(PAT_NUM.findall(rev))
    bad_nums = [n for n in plan.get("numbers", []) if n not in rev_nums]
    return {"passed": len(bad_locks) == 0 and len(bad_nums) == 0, "locked_violations": bad_locks, "dropped_numbers": bad_nums}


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
    ap = argparse.ArgumentParser(description="l35 expert hedge verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "diff", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--plan")
    ap.add_argument("--revised")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_draft(pathlib.Path(args.input_dir))
    elif args.mode == "diff":
        res = diff_check(pathlib.Path(args.plan), pathlib.Path(args.revised))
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
