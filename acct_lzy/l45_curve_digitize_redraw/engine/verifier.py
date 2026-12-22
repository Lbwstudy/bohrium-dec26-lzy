#!/usr/bin/env python3
"""LZY Class-Based Verifier for l45_curve_digitize_redraw (challenge-c429b75d)."""
import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ENGINE_DIR = Path(__file__).resolve().parent
PKG_ROOT = ENGINE_DIR.parent
DIGITIZER_SCRIPT = PKG_ROOT / "digitize.py"


class LzyDigitizeVerifier:
    """Modular inspect/analyze/check orchestrator for curve & bar digitization."""

    CHALLENGE_ID = "challenge-c429b75d"

    def __init__(self, input_dir: Path) -> None:
        self.input_dir = input_dir

    def inspect_workspace(self) -> dict[str, Any]:
        entries = []
        if self.input_dir.is_dir():
            entries = [p.relative_to(self.input_dir).as_posix() for p in sorted(self.input_dir.rglob("*")) if p.is_file()]
        cpath = self.input_dir / "case.json"
        cdata = json.loads(cpath.read_text(encoding="utf-8")) if cpath.is_file() else {}
        return {
            "challenge_id": self.CHALLENGE_ID,
            "mode": "inspect",
            "total_files": len(entries),
            "raster_images": [x for x in entries if x.lower().endswith((".png", ".jpg", ".jpeg"))],
            "case_id": cdata.get("case_id", "l45-case"),
        }

    def run_analysis(self, out_path: Path, case_json: Path | None = None) -> dict[str, Any]:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        cmd = [sys.executable, str(DIGITIZER_SCRIPT), "--input-dir", str(self.input_dir), "--out", str(out_path)]
        if case_json is not None:
            cmd.extend(["--case-json", str(case_json)])
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if proc.returncode != 0:
            err_payload = {"case_id": "l45-case", "status": "error", "stderr": proc.stderr}
            out_path.write_text(json.dumps(err_payload, ensure_ascii=False, indent=2), encoding="utf-8")
            return err_payload
        return json.loads(out_path.read_text(encoding="utf-8")) if out_path.is_file() else {"status": "completed"}

    @staticmethod
    def validate_svg_editability(svg_path: Path) -> list[str]:
        if not svg_path.is_file():
            return []
        content = svg_path.read_text(encoding="utf-8", errors="replace")
        errs = []
        if "<text" not in content:
            errs.append("figure.svg missing <text> elements")
        if "data:image/" in content or "<image" in content:
            errs.append("figure.svg contains embedded raster")
        return errs

    @staticmethod
    def check_contract(case_path: Path, result_path: Path) -> dict[str, Any]:
        issues: list[str] = []
        case_obj = json.loads(case_path.read_text(encoding="utf-8")) if case_path.is_file() else {}
        res_obj = json.loads(result_path.read_text(encoding="utf-8")) if result_path.is_file() else {}
        if not res_obj.get("status"):
            issues.append("Missing status in result.json")
        for req in case_obj.get("output_contract", {}).get("required_fields", []):
            if req not in res_obj:
                issues.append(f"Missing contract field: {req}")
        csv_p = result_path.parent / "data.csv"
        if csv_p.is_file():
            with csv_p.open("r", encoding="utf-8") as fh:
                rows = list(csv.reader(fh))
            if not rows or rows[0] != ["series", "x", "y"] or len(rows) < 2:
                issues.append("Invalid or empty data.csv")
        issues.extend(LzyDigitizeVerifier.validate_svg_editability(result_path.parent / "figure.svg"))
        return {"passed": len(issues) == 0, "errors": issues, "case_id": res_obj.get("case_id"), "verifier": "lzy"}


def main() -> int:
    parser = argparse.ArgumentParser(description="l45 verifier")
    parser.add_argument("--mode", choices=["inspect", "analyze", "check"], required=True)
    parser.add_argument("--input-dir", default="/input")
    parser.add_argument("--case-json", default=None)
    parser.add_argument("--result-json", default=None)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    verifier = LzyDigitizeVerifier(Path(args.input_dir))
    if args.mode == "inspect":
        out_p.write_text(json.dumps(verifier.inspect_workspace(), ensure_ascii=False, indent=2), encoding="utf-8")
    elif args.mode == "analyze":
        verifier.run_analysis(out_p, Path(args.case_json) if args.case_json else None)
    else:
        cp = Path(args.case_json) if args.case_json else Path(args.input_dir) / "case.json"
        rp = Path(args.result_json) if args.result_json else out_p.parent / "result.json"
        out_p.write_text(json.dumps(verifier.check_contract(cp, rp), ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
