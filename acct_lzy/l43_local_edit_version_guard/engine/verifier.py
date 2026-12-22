#!/usr/bin/env python3
"""庐州月 verifier for l43_local_edit_version_guard (challenge-0000dcf9).

--mode inspect : list workspace and picture sizes
--mode analyze : stage one surgical prompt per edit round in /app/work
--mode compare : region drift between two versions (--baseline, --edited, --roi x0,y0,x1,y1 ...)
--mode check   : contract check of result.json
"""
import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

CHANNEL_JUMP = 24
MAX_OUTSIDE_PCT = 2.5
MIN_INSIDE_PCT = 0.5
# Gate rules:
# - changed_outside_pct > 2.5% -> unwanted_drift = True
# - changed_inside_pct < 0.5%  -> requested_edit_seen = False
# - canvas shape mismatch      -> canvas_mismatch = True

def _parse_roi_list(raw: list[str]) -> list[tuple[int, int, int, int]]:
    """Parse repeatable --roi x0,y0,x1,y1 flags into integer 4-tuples."""
    out: list[tuple[int, int, int, int]] = []
    for item in raw:
        parts = [int(v.strip()) for v in item.split(",")]
        if len(parts) != 4:
            raise ValueError(f"Invalid --roi '{item}', expected x0,y0,x1,y1")
        out.append((parts[0], parts[1], parts[2], parts[3]))
    return out


def _rgb(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB"), dtype=np.int16)


def measure_region_drift(baseline_img: Path, edited_img: Path, roi_boxes: list[tuple[int, int, int, int]]) -> dict[str, Any]:
    """Pixel change share inside the regions of interest versus everywhere else."""
    base, new = _rgb(baseline_img), _rgb(edited_img)
    if base.shape != new.shape:
        return {"canvas_mismatch": True, "base_shape": list(base.shape), "edited_shape": list(new.shape),
                "unwanted_drift": True, "requested_edit_seen": True}
    delta = np.abs(base - new)
    moved = delta.max(axis=2) > CHANNEL_JUMP
    roi = np.zeros(moved.shape, dtype=bool)
    for (x0, y0, x1, y1) in roi_boxes:
        roi[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = True
    n_in, n_out = int(roi.sum()), int((~roi).sum())
    pct_out = 100.0 * int((moved & ~roi).sum()) / max(1, n_out)
    pct_in = 100.0 * int((moved & roi).sum()) / max(1, n_in) if n_in else 0.0
    return {
        "canvas_mismatch": False,
        "roi_share_pct": round(100.0 * n_in / moved.size, 3),
        "changed_outside_pct": round(pct_out, 4),
        "changed_inside_pct": round(pct_in, 4),
        "mean_delta_outside": round(float(delta.mean(axis=2)[~roi].mean()), 4) if n_out else 0.0,
        "unwanted_drift": pct_out > MAX_OUTSIDE_PCT,
        "requested_edit_seen": (pct_in >= MIN_INSIDE_PCT) if n_in else bool(moved.any()),
    }


def build_chain_ledger(files: list[Path], rois_by_round: list[list[tuple[int, int, int, int]]]) -> dict[str, Any]:
    steps = []
    for k in range(1, len(files)):
        rois = rois_by_round[k - 1] if k - 1 < len(rois_by_round) else []
        m = measure_region_drift(files[k - 1], files[k], rois)
        m["round"] = k
        steps.append(m)
    return {"files": [str(f) for f in files], "steps": steps,
            "chain_clean": all((not s["unwanted_drift"]) and s["requested_edit_seen"] for s in steps)}


def stage_round_prompts(case: dict[str, Any], work: Path) -> list[str]:
    rounds = case.get("rounds") or case.get("edits") or []
    out = []
    for i, r in enumerate(rounds, 1):
        change = (r.get("change") or r.get("instruction") or r.get("target") or "") if isinstance(r, dict) else str(r)
        lock = r.get("keep") if isinstance(r, dict) else None
        out.append(
            f"第{i}轮 / Round {i}: base = version {i - 1} (delivered file).\n"
            f"只改 / Change only: {change}\n"
            f"保持不变 / Everything else identical: icons, colours, fonts, arrows, legend, axes, background"
            + (f", plus {lock}" if lock else "") + ".\n"
            "不要整图重绘 / do not redraw the whole figure; do not undo earlier rounds; keep the canvas size."
        )
    work.mkdir(parents=True, exist_ok=True)
    (work / "lzy_round_prompts.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def run_inspect(in_dir: Path) -> dict[str, Any]:
    pics = []
    for p in sorted(list(in_dir.rglob("*.png")) + list(in_dir.rglob("*.jpg"))) if in_dir.is_dir() else []:
        try:
            with Image.open(p) as im:
                pics.append({"file": p.name, "w": im.width, "h": im.height})
        except Exception as exc:
            pics.append({"file": p.name, "error": str(exc)})
    return {"challenge_id": "challenge-0000dcf9", "pictures": pics}


def run_analyze(in_dir: Path, out: Path, case_json: Path | None) -> dict[str, Any]:
    cp = case_json if case_json else in_dir / "case.json"
    case = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    prompts = stage_round_prompts(case, out.parent)
    res = {"case_id": case.get("case_id", "l43-case"), "challenge_id": "challenge-0000dcf9", "status": "completed",
           "output_mode": "work_only", "rounds": len(prompts),
           "reminder": "chain every round from the previously delivered version and run --mode compare after each edit"}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return res


def run_check(case_json: Path, result_json: Path) -> dict[str, Any]:
    if not result_json.is_file():
        return {"passed": False, "errors": [f"missing {result_json}"]}
    res = json.loads(result_json.read_text(encoding="utf-8"))
    errs = []
    if case_json.is_file():
        c = json.loads(case_json.read_text(encoding="utf-8"))
        errs += [f"missing required field: {k}" for k in (c.get("output_contract") or {}).get("required_fields", []) if k not in res]
        if c.get("case_id") and res.get("case_id") != c["case_id"]:
            errs.append("case_id mismatch")
    return {"passed": not errs, "errors": errs}


def main() -> int:
    ap = argparse.ArgumentParser(description="lzy verifier for l43 version-guarded edits")
    ap.add_argument("--mode", choices=["inspect", "analyze", "compare", "check"], required=True)
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--case-json", default=None)
    ap.add_argument("--result-json", default="/app/output/result.json")
    ap.add_argument("--baseline", default=None)
    ap.add_argument("--edited", default=None)
    ap.add_argument("--roi", action="append", default=[], help="x0,y0,x1,y1 (repeatable)")
    ap.add_argument("--out", default="/app/work/lzy_out.json")
    a = ap.parse_args()
    out = Path(a.out)
    if a.mode == "inspect":
        res = run_inspect(Path(a.input_dir))
    elif a.mode == "analyze":
        res = run_analyze(Path(a.input_dir), out, Path(a.case_json) if a.case_json else None)
    elif a.mode == "compare":
        boxes = [tuple(int(v) for v in s.split(",")) for s in a.roi]
        res = measure_region_drift(Path(a.baseline), Path(a.edited), boxes)  # type: ignore[arg-type]
    else:
        cj = Path(a.case_json) if a.case_json else Path(a.input_dir) / "case.json"
        res = run_check(cj, Path(a.result_json))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": "ok", "mode": a.mode}))
    return 0 if (a.mode != "check" or res.get("passed")) else 1


if __name__ == "__main__":
    raise SystemExit(main())
