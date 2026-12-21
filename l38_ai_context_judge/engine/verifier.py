#!/usr/bin/env python3
"""Expert verifier for l38_ai_context_judge (ai-53cb5f80)."""
import argparse
import json
import pathlib
import re
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
PAT_CID = re.compile(r"\b([A-Z]\d+-\d+)\b")
BINARY = ("应修改", "应保留")


def _has_yellow(r_el: ET.Element) -> bool:
    rpr = r_el.find(f"{W_NS}rPr")
    if rpr is None:
        return False
    hl = rpr.find(f"{W_NS}highlight")
    if hl is not None and str(hl.attrib.get(f"{W_NS}val", "")).lower() == "yellow":
        return True
    shd = rpr.find(f"{W_NS}shd")
    return shd is not None and str(shd.attrib.get(f"{W_NS}fill", "")).upper() in {"FFFF00", "YELLOW"}


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_docx(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    cands = []
    for dp in sorted(input_dir.rglob("*.docx")):
        with zipfile.ZipFile(dp, "r") as zf:
            if "word/document.xml" not in zf.namelist():
                continue
            root = ET.fromstring(zf.read("word/document.xml"))
        for idx, p in enumerate(root.iter(f"{W_NS}p"), start=1):
            txt = "".join(t.text or "" for t in p.iter(f"{W_NS}t")).strip()
            if not txt:
                continue
            ys = ["".join(t.text or "" for t in r.iter(f"{W_NS}t")).strip() for r in p.findall(f"{W_NS}r") if _has_yellow(r)]
            ys = [y for y in ys if y]
            ids = PAT_CID.findall(txt)
            if ys or ids:
                cands.append({"candidate_id": ids[0] if ids else f"P-{idx}", "para": idx, "highlight": " ".join(ys) if ys else txt, "context": txt})
    return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "candidates": cands}


def validate_output(cand_p: pathlib.Path, judg_p: pathlib.Path) -> dict[str, Any]:
    c_obj = json.loads(cand_p.read_text(encoding="utf-8"))
    j_obj = json.loads(judg_p.read_text(encoding="utf-8"))
    exp = [c["candidate_id"] for c in c_obj.get("candidates", [])]
    rows = j_obj.get("judgments", [])
    got = [r.get("candidate_id") for r in rows]
    errs = []
    if set(exp) != set(got) or len(exp) != len(got):
        errs.append("Candidate ID set mismatch")
    for r in rows:
        if r.get("verdict") not in BINARY:
            errs.append(f"Invalid verdict: {r.get('verdict')}")
    return {"passed": len(errs) == 0, "errors": errs, "count": len(rows)}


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
    ap = argparse.ArgumentParser(description="l38 expert context judge verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "validate", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--candidates")
    ap.add_argument("--judgments")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_docx(pathlib.Path(args.input_dir))
    elif args.mode == "validate":
        res = validate_output(pathlib.Path(args.candidates), pathlib.Path(args.judgments))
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
