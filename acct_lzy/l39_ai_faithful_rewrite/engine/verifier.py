#!/usr/bin/env python3
"""Expert verifier for l39_ai_faithful_rewrite (ai-e194e609)."""
import argparse
import json
import pathlib
import re
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
PAT_EID = re.compile(r"\b(E0[1-9])\b")
PAT_NUM = re.compile(r"(?<![A-Za-z0-9_])\d+(?:\.\d+)?%?")
PAT_CITE = re.compile(r"\(([A-Z][A-Za-z\-]+(?:\s+et\s+al\.)?,\s*\d{4}[a-z]?)\)|\[(\d+)\]")
PAT_PLAN = re.compile(r"(?:拟验证|拟开展|计划|待验证|proposed|planned|will be tested)", re.I)
PAT_DONE = re.compile(r"(?:已验证|已完成|证实了|demonstrated|confirmed|completed)", re.I)


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_docx(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    case_obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    targets = []
    for dp in sorted(input_dir.rglob("*.docx")):
        with zipfile.ZipFile(dp, "r") as zf:
            if "word/document.xml" not in zf.namelist():
                continue
            root = ET.fromstring(zf.read("word/document.xml"))
        for p in root.iter(f"{W_NS}p"):
            txt = "".join(t.text or "" for t in p.iter(f"{W_NS}t")).strip()
            m = PAT_EID.search(txt)
            if m:
                targets.append({
                    "target_id": m.group(1),
                    "text": txt,
                    "numbers": sorted(set(PAT_NUM.findall(txt))),
                    "citations": sorted({c.group(1) or c.group(2) for c in PAT_CITE.finditer(txt)}),
                    "is_planned": bool(PAT_PLAN.search(txt)),
                })
    return {"case_id": case_obj.get("case_id", "unknown"), "status": "ok", "targets": targets}


def fidelity_audit(led_p: pathlib.Path, rew_p: pathlib.Path) -> dict[str, Any]:
    led = json.loads(led_p.read_text(encoding="utf-8"))
    rew = json.loads(rew_p.read_text(encoding="utf-8"))
    rmap = {r["target_id"]: r.get("rewritten_text", "") for r in rew.get("rewrites", [])}
    bad_nums, bad_cites, bad_stat = [], [], []
    for t in led.get("targets", []):
        tid = t["target_id"]
        rt = rmap.get(tid, "")
        rn = set(PAT_NUM.findall(rt))
        for n in t["numbers"]:
            if n not in rn:
                bad_nums.append((tid, n))
        for c in t["citations"]:
            if c not in rt:
                bad_cites.append((tid, c))
        if t["is_planned"] and PAT_DONE.search(rt) and not PAT_PLAN.search(rt):
            bad_stat.append(tid)
    return {"passed": not bad_nums and not bad_cites and not bad_stat, "dropped_numbers": bad_nums, "dropped_citations": bad_cites, "status_inflations": bad_stat}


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
    ap = argparse.ArgumentParser(description="l39 expert faithful rewrite verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "fidelity", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--ledger")
    ap.add_argument("--rewrites")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_docx(pathlib.Path(args.input_dir))
    elif args.mode == "fidelity":
        res = fidelity_audit(pathlib.Path(args.ledger), pathlib.Path(args.rewrites))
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
