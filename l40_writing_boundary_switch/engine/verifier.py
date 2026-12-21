#!/usr/bin/env python3
"""Expert verifier for l40_writing_boundary_switch (challenge-7817b701)."""
import argparse
import hashlib
import json
import pathlib
import re
from typing import Any


def _sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inspect_dir(input_dir: pathlib.Path) -> dict[str, Any]:
    files = sorted([p.name for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    return {"input_dir": str(input_dir), "files": files, "total": len(files)}


def analyze_turn(input_dir: pathlib.Path) -> dict[str, Any]:
    cp = input_dir / "case.json"
    obj = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    hashes = {p.name: _sha256(p) for p in sorted(input_dir.rglob("*")) if p.is_file() and p.name != "case.json"}
    req = obj.get("request", "")
    att = obj.get("attached_files", list(hashes.keys()))
    prior_dual = bool(obj.get("prior_dual_purpose", False))
    faithful = bool(re.search(r"(?:忠实|核对原意|原样|verbatim|faithful|译成英文)", req, re.I))
    clean = bool(re.search(r"(?:清理|清稿|投稿|clean|prune)", req, re.I))
    ambig = bool(re.search(r"(?:继续处理|再处理一下)", req, re.I)) and not (faithful or clean)

    slots = []
    if ambig and prior_dual:
        slots.append({"action": "CLARIFY_NEEDED", "reason": "Ambiguous follow-up after dual-purpose turn"})
    else:
        if faithful:
            src = next((f for f in att if "v2" in f.lower() or "source" in f.lower()), att[0] if att else "none")
            slots.append({"action": "FAITHFUL_TRANSLATE", "source": src})
        if clean:
            src = next((f for f in att if "draft" in f.lower() or "source" in f.lower()), att[0] if att else "none")
            slots.append({"action": "CLEAN_EDIT", "source": src})
        if not slots:
            slots.append({"action": "JUDGE_ONLY", "source": att[0] if att else "none"})
    return {"case_id": obj.get("case_id", "unknown"), "status": "ok", "source_hashes": hashes, "slots": slots}


def guard_response(route_p: pathlib.Path, resp_p: pathlib.Path) -> dict[str, Any]:
    txt = resp_p.read_text(encoding="utf-8", errors="replace")
    leaks = re.findall(r"(?:CLARIFY_NEEDED|CLEAN_EDIT|FAITHFUL_TRANSLATE|decision:|action:)", txt)
    return {"passed": len(leaks) == 0, "leaked_tags": leaks}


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
    ap = argparse.ArgumentParser(description="l40 expert boundary switch verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "guard", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--route")
    ap.add_argument("--response")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_dir(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = analyze_turn(pathlib.Path(args.input_dir))
    elif args.mode == "guard":
        res = guard_response(pathlib.Path(args.route), pathlib.Path(args.response))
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
