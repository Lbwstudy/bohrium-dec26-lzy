#!/usr/bin/env python3
"""Expert verifier for l34_paper_writing_from_mat (challenge-308a6fdc)."""
import argparse
import csv
import json
import pathlib
import re
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NUM_PAT = re.compile(r"(?<![A-Za-z0-9_])(\d+(?:\.\d+)?)")
DOI_PAT = re.compile(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+")
CITE_PAT = re.compile(r"\(([A-Z][A-Za-z\-]+(?:\s+et\s+al\.)?,\s*\d{4}[a-z]?)\)|\[(\d+(?:[-,]\s*\d+)*)\]")


def _docx_paragraphs(p: pathlib.Path) -> list[str]:
    out = []
    with zipfile.ZipFile(p, "r") as zf:
        if "word/document.xml" not in zf.namelist():
            return out
        root = ET.fromstring(zf.read("word/document.xml"))
    for para in root.iter(f"{W_NS}p"):
        t = "".join(x.text or "" for x in para.iter(f"{W_NS}t")).strip()
        if t:
            out.append(t)
    return out


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_materials(input_dir: pathlib.Path) -> dict[str, Any]:
    case_p = input_dir / "case.json"
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    nums, dois, cites, file_stats = set(), set(), set(), []
    for p in sorted(input_dir.rglob("*")):
        if not p.is_file():
            continue
        ext = p.suffix.lower()
        txt = ""
        if ext in {".md", ".txt", ".bib", ".tex", ".json"}:
            txt = p.read_text(encoding="utf-8", errors="replace")
        elif ext in {".csv", ".tsv"}:
            delim = "\t" if ext == ".tsv" else ","
            with p.open("r", encoding="utf-8", errors="replace", newline="") as fh:
                txt = " ".join(" ".join(r) for r in csv.reader(fh, delimiter=delim))
        elif ext == ".docx":
            txt = "\n".join(_docx_paragraphs(p))
        if txt:
            n_set = set(NUM_PAT.findall(txt))
            d_set = set(DOI_PAT.findall(txt))
            c_set = {m.group(1) or m.group(2) for m in CITE_PAT.finditer(txt)}
            nums.update(n_set); dois.update(d_set); cites.update(c_set)
            file_stats.append({"file": p.name, "numbers": len(n_set), "citations": len(c_set)})
    return {
        "case_id": case_obj.get("case_id", "unknown"),
        "status": "ok",
        "file_stats": file_stats,
        "numbers": sorted(nums),
        "dois": sorted(dois),
        "citations": sorted(cites),
    }


def audit_draft(index_p: pathlib.Path, draft_p: pathlib.Path) -> dict[str, Any]:
    idx = json.loads(index_p.read_text(encoding="utf-8"))
    txt = draft_p.read_text(encoding="utf-8", errors="replace")
    d_nums = set(NUM_PAT.findall(txt))
    d_cites = {m.group(1) or m.group(2) for m in CITE_PAT.finditer(txt)}
    bad_nums = sorted(n for n in d_nums if n not in set(idx.get("numbers", [])))
    bad_cites = sorted(c for c in d_cites if c not in set(idx.get("citations", [])))
    return {"passed": len(bad_nums) == 0 and len(bad_cites) == 0, "ungrounded_numbers": bad_nums, "orphan_citations": bad_cites}


def check_result(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    res_obj = json.loads(res_p.read_text(encoding="utf-8"))
    errs = []
    if not res_obj.get("case_id"):
        errs.append("Missing case_id")
    if not res_obj.get("status"):
        errs.append("Missing status")
    for k in case_obj.get("output_contract", {}).get("required_fields", []):
        if f := k not in res_obj:
            errs.append(f"Missing field: {k}")
    return {"passed": len(errs) == 0, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="l34 expert writing verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "audit", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--index")
    ap.add_argument("--draft")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_materials(pathlib.Path(args.input_dir))
    elif args.mode == "audit":
        res = audit_draft(pathlib.Path(args.index), pathlib.Path(args.draft))
    else:
        res = check_result(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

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
