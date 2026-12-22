#!/usr/bin/env python3
"""Expert decision-tree verifier for l29_sci_figure_interp (challenge-f35e4ca5)."""
import argparse
import csv
import json
import pathlib
import re
from typing import Any

import numpy as np
from PIL import Image

ALLOWED_TIERS = ("图中直接可读", "合理推断", "无法确定")
RASTER_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}


def inspect_workspace(input_dir: pathlib.Path) -> dict[str, Any]:
    all_files = sorted([p for p in input_dir.rglob("*") if p.is_file()]) if input_dir.exists() else []
    rasters = [p.name for p in all_files if p.suffix.lower() in RASTER_EXTS]
    tables = [p.name for p in all_files if p.suffix.lower() in {".csv", ".tsv"}]
    docs = [p.name for p in all_files if p.suffix.lower() in {".md", ".txt", ".json"}]
    return {"input_dir": str(input_dir), "rasters": rasters, "tables": tables, "docs": docs, "count": len(all_files)}


def analyze_raster(img_p: pathlib.Path) -> dict[str, Any]:
    with Image.open(img_p) as im:
        rgb = im.convert("RGB")
        w, h = rgb.size
        arr = np.asarray(rgb, dtype=np.uint8)
    fg = np.any(arr < 242, axis=2)
    ys, xs = np.where(fg)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else [0, 0, w, h]
    dark = np.all(arr < 85, axis=2)
    h_lines = [int(i) for i in np.where(dark.mean(axis=1) > 0.35)[0][:6]]
    v_lines = [int(i) for i in np.where(dark.mean(axis=0) > 0.35)[0][:6]]
    sat = arr[(arr.max(axis=2).astype(np.int16) - arr.min(axis=2).astype(np.int16)) > 40]
    clusters = len({(int(r) // 64, int(g) // 64, int(b) // 64) for r, g, b in sat[:: max(1, len(sat) // 1500)]}) if len(sat) else 0
    return {
        "file": img_p.name,
        "size": [w, h],
        "ink_bbox": bbox,
        "h_axis_y": h_lines,
        "v_axis_x": v_lines,
        "color_clusters": clusters,
    }


def analyze_table(tbl_p: pathlib.Path) -> dict[str, Any]:
    delim = "\t" if tbl_p.suffix.lower() == ".tsv" else ","
    with tbl_p.open("r", encoding="utf-8", errors="replace", newline="") as fh:
        rows = [r for r in csv.reader(fh, delimiter=delim) if any(c.strip() for c in r)]
    hdr = rows[0] if rows else []
    body = rows[1:] if len(rows) > 1 else []
    units = {h: m.group(1) for h in hdr if (m := re.search(r"\(([^)]+)\)", h))}
    return {"file": tbl_p.name, "headers": hdr, "rows": len(body), "units": units}


def detect_gaps(input_dir: pathlib.Path, rasters: list[str]) -> list[dict[str, str]]:
    present = {m.group(1).lower() for name in rasters for m in re.finditer(r"(?:fig|figure)[_\-\s]*([sS]?\d+)", name, re.I)}
    gaps, seen = [], set()
    for p in sorted(input_dir.rglob("*")):
        if p.is_file() and p.suffix.lower() in {".md", ".txt", ".json"}:
            txt = p.read_text(encoding="utf-8", errors="replace")
            for m in re.finditer(r"(?:Fig\.?|Figure)\s*([S]?\d+[a-z]?)", txt, re.I):
                fid = m.group(1)
                base = re.sub(r"[a-z]+$", "", fid, flags=re.I).lower()
                if rasters and base not in present and fid.lower() not in seen:
                    seen.add(fid.lower())
                    gaps.append({"figure": f"Fig. {fid}", "tier": "无法确定", "reason": "No raster image supplied."})
    return gaps


def run_analyze(input_dir: pathlib.Path) -> dict[str, Any]:
    inv = inspect_workspace(input_dir)
    case_p = input_dir / "case.json"
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    rasters = [analyze_raster(input_dir / n) for n in inv["rasters"] if (input_dir / n).is_file()]
    tables = [analyze_table(input_dir / n) for n in inv["tables"] if (input_dir / n).is_file()]
    gaps = detect_gaps(input_dir, inv["rasters"])
    return {
        "case_id": case_obj.get("case_id", "unknown"),
        "status": "ok",
        "raster_analysis": rasters,
        "table_analysis": tables,
        "missing_visual_gaps": gaps,
        "uncertainties": [g["reason"] for g in gaps],
    }


def check_contract(case_p: pathlib.Path, res_p: pathlib.Path) -> dict[str, Any]:
    case_obj = json.loads(case_p.read_text(encoding="utf-8")) if case_p.is_file() else {}
    res_obj = json.loads(res_p.read_text(encoding="utf-8"))
    errs = []
    if not res_obj.get("case_id"):
        errs.append("Missing case_id")
    if not res_obj.get("status"):
        errs.append("Missing status")
    for f in case_obj.get("output_contract", {}).get("required_fields", []):
        if f not in res_obj:
            errs.append(f"Missing required field: {f}")
    for item in res_obj.get("claims", []):
        if item.get("evidence_tier") and item["evidence_tier"] not in ALLOWED_TIERS:
            errs.append(f"Invalid tier: {item['evidence_tier']}")
    return {"passed": len(errs) == 0, "errors": errs, "case_id": res_obj.get("case_id")}


def main() -> int:
    ap = argparse.ArgumentParser(description="l29 expert figure verifier")
    ap.add_argument("--mode", required=True, choices=["inspect", "analyze", "check"])
    ap.add_argument("--input-dir")
    ap.add_argument("--case-json")
    ap.add_argument("--result-json")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.mode == "inspect":
        res = inspect_workspace(pathlib.Path(args.input_dir))
    elif args.mode == "analyze":
        res = run_analyze(pathlib.Path(args.input_dir))
    else:
        res = check_contract(pathlib.Path(args.case_json), pathlib.Path(args.result_json))

    out_p = pathlib.Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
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
