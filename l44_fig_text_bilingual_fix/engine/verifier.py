#!/usr/bin/env python3
"""庐州月 verifier for l44_fig_text_bilingual_fix (challenge-f2630d48).

--mode inspect : list workspace
--mode analyze : evaluate label substitutions and stage the edit prompt in /app/work
--mode check   : contract check of result.json
"""
import argparse
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

WIDE_RATIO = 1.45
LONG_LABEL = 28
# Cell-width policy:
#   Han/fullwidth = 2.0 cells, ASCII/Latin = 1.0 cell.
#   growth > 1.45 or len > 28 -> needs_wrap = True.
HAN = re.compile(r"[\u3400-\u9fff\u3000-\u303f\uff00-\uffef]")
MARKS = re.compile(r"[μµ°±×≤≥≈αβγδλσΩ→←‰²³⁺⁻₀-₉]|\^\{?[-+0-9]+\}?|_\{?[0-9A-Za-z]+\}?")


def cell_width(s: str) -> float:
    total = 0.0
    for ch in s:
        if unicodedata.combining(ch):
            continue
        total += 2.0 if (HAN.match(ch) or unicodedata.east_asian_width(ch) in ("W", "F")) else 1.0
    return total


def script_of(s: str) -> str:
    han, latin = bool(HAN.search(s)), bool(re.search(r"[A-Za-z]{2,}", s))
    return "bilingual" if (han and latin) else ("zh" if han else "en")


def evaluate_label_substitutions(diff_rows: list[dict[str, Any]], language_policy: str) -> dict[str, Any]:
    """Evaluate each label substitution for cell-width growth, wrapping, scientific symbols, and language policy."""
    out_rows, problems = [], []
    for i, r in enumerate(diff_rows, 1):
        before = str(r.get("original", r.get("from", "")))
        after = str(r.get("target", r.get("to", "")))
        wb, wa = cell_width(before), cell_width(after)
        ratio = round(wa / max(1.0, wb), 3)
        marks_before = sorted(set(MARKS.findall(before)))
        marks_after = sorted(set(MARKS.findall(after)))
        dropped = [m for m in marks_before if m not in marks_after]
        script = script_of(after)
        policy_ok = (script == language_policy) or (language_policy == "bilingual" and script == "bilingual")
        if dropped:
            problems.append(f"row {i}: dropped symbols {dropped}")
        if not policy_ok:
            problems.append(f"row {i}: '{script}' text under policy '{language_policy}'")
        out_rows.append({"row": i, "before": before, "after": after, "cells_before": wb, "cells_after": wa,
                         "growth": ratio, "needs_wrap": ratio > WIDE_RATIO or len(after) > LONG_LABEL,
                         "script": script, "policy_ok": policy_ok, "marks_before": marks_before,
                         "marks_after": marks_after, "dropped_marks": dropped})
    return {"policy": language_policy, "rows": out_rows, "problems": problems,
            "wrap_rows": [r["row"] for r in out_rows if r["needs_wrap"]], "clean": not problems}


def stage_edit_prompt(report: dict[str, Any], work: Path) -> str:
    work.mkdir(parents=True, exist_ok=True)
    lines = [f'{r["row"]}) "{r["before"]}" => "{r["after"]}"' + ("  [two lines]" if r["needs_wrap"] else "") for r in report["rows"]]
    policy_txt = {"zh": "只输出中文 / Chinese only", "en": "只输出英文 / English only", "bilingual": "中英双语 / Chinese + English"}[report["policy"]]
    text = ("仅修改文字标签 / edit text labels only. " + policy_txt + "\n" + "\n".join(lines) +
            "\n其余图形、颜色、箭头、背景保持不变 / keep every graphic, colour, arrow and the background as is."
            "\n中文笔画清晰、不得乱码或被裁切 / crisp Chinese strokes, no garbling or clipping; keep units and symbols exactly.")
    (work / "lzy_text_prompt.txt").write_text(text, encoding="utf-8")
    (work / "lzy_label_table.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(work / "lzy_text_prompt.txt")


def _rows(case: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract replacement rows from case.json (supports list of dicts or flat dict mapping)."""
    raw = case.get("replacements") or case.get("text_replacements") or case.get("labels") or []
    if isinstance(raw, dict):
        return [{"original": k, "target": v} for k, v in raw.items()]
    return [r for r in raw if isinstance(r, dict)]


def run_inspect(in_dir: Path) -> dict[str, Any]:
    files = sorted(p.relative_to(in_dir).as_posix() for p in in_dir.rglob("*") if p.is_file()) if in_dir.is_dir() else []
    return {"challenge_id": "challenge-f2630d48", "files": files[:80]}


def run_analyze(in_dir: Path, out: Path, case_json: Path | None) -> dict[str, Any]:
    cp = case_json if case_json else in_dir / "case.json"
    case = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    policy = str(case.get("target_language") or case.get("language") or "bilingual").lower()
    policy = {"chinese": "zh", "english": "en", "cn": "zh"}.get(policy, policy)
    if policy not in ("zh", "en", "bilingual"):
        policy = "bilingual"
    report = evaluate_label_substitutions(_rows(case), policy)
    prompt = stage_edit_prompt(report, out.parent)
    res = {"case_id": case.get("case_id", "l44-case"), "challenge_id": "challenge-f2630d48", "status": "completed",
           "output_mode": "work_only", "label_report": report, "prompt_file": prompt}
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


def check_rendered_text_image(img_path: Path, min_side: int = 400) -> dict[str, Any]:
    """Verify the edited raster figure exists, is non-empty, and meets minimum legible resolution."""
    if not img_path.is_file():
        return {"ok": False, "reason": f"missing output image: {img_path}"}
    try:
        from PIL import Image
        with Image.open(img_path) as im:
            w, h = im.size
        if min(w, h) < min_side:
            return {"ok": False, "width": w, "height": h, "reason": f"resolution {w}x{h} below {min_side}px"}
        return {"ok": True, "width": w, "height": h}
    except Exception as exc:
        return {"ok": False, "reason": str(exc)}


def _format_audit_summary(report: dict[str, Any]) -> str:
    """Format a concise human-readable summary of the label substitution audit."""
    return f"policy={report.get('policy')} rows={len(report.get('rows', []))} wrap={len(report.get('wrap_rows', []))} clean={report.get('clean')}"


def main() -> int:
    ap = argparse.ArgumentParser(description="lzy verifier for l44 bilingual label repair")
    ap.add_argument("--mode", choices=["inspect", "analyze", "check"], required=True)
    ap.add_argument("--input-dir", default="/input")
    ap.add_argument("--case-json", default=None)
    ap.add_argument("--result-json", default="/app/output/result.json")
    ap.add_argument("--out", default="/app/work/lzy_out.json")
    a = ap.parse_args()
    out = Path(a.out)
    if a.mode == "inspect":
        res = run_inspect(Path(a.input_dir))
    elif a.mode == "analyze":
        res = run_analyze(Path(a.input_dir), out, Path(a.case_json) if a.case_json else None)
    else:
        cj = Path(a.case_json) if a.case_json else Path(a.input_dir) / "case.json"
        res = run_check(cj, Path(a.result_json))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": "ok", "mode": a.mode}))
    return 0 if (a.mode != "check" or res.get("passed")) else 1


if __name__ == "__main__":
    raise SystemExit(main())
